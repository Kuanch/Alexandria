"""Semantic search using sentence-transformers and ChromaDB."""
from typing import List, Optional, Dict, Any
from pathlib import Path

from ..config import settings


class SemanticSearchService:
    """Vector-based semantic search using ChromaDB."""

    def __init__(self, chroma_path: Optional[Path] = None, model_name: Optional[str] = None):
        self.chroma_path = chroma_path or settings.chroma_db_path
        self.model_name = model_name or settings.embedding_model
        self._model = None
        self._client = None
        self._collection = None

    @property
    def model(self):
        """Lazy-load the embedding model."""
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(self.model_name)
        return self._model

    @property
    def collection(self):
        """Lazy-load the ChromaDB collection."""
        if self._collection is None:
            import chromadb
            self.chroma_path.mkdir(parents=True, exist_ok=True)
            self._client = chromadb.PersistentClient(path=str(self.chroma_path))
            self._collection = self._client.get_or_create_collection(
                name="knowledge_articles",
                metadata={"hnsw:space": "cosine"}
            )
        return self._collection

    def embed_text(self, text: str) -> List[float]:
        """Generate embedding for a single text."""
        embedding = self.model.encode(text, normalize_embeddings=True)
        return embedding.tolist()

    def prepare_document(self, article: Dict[str, Any]) -> str:
        """Combine fields for embedding."""
        parts = [
            article.get("title", ""),
            article.get("title", ""),  # Repeat title for weight
            article.get("original_question", "") or "",
            (article.get("explanation", "") or "")[:2000],  # Truncate long text
        ]
        return " ".join(filter(None, parts))

    def index_article(self, article: Dict[str, Any]):
        """Index a single article."""
        doc = self.prepare_document(article)
        embedding = self.embed_text(doc)

        self.collection.upsert(
            ids=[article["id"]],
            documents=[doc],
            embeddings=[embedding],
            metadatas=[{
                "title": article.get("title", ""),
                "category": article.get("category", ""),
            }]
        )

    def index_batch(self, articles: List[Dict[str, Any]], batch_size: int = 100):
        """Index articles in batches for efficiency."""
        for i in range(0, len(articles), batch_size):
            batch = articles[i:i + batch_size]
            documents = [self.prepare_document(a) for a in batch]
            embeddings = self.model.encode(documents, normalize_embeddings=True)

            self.collection.upsert(
                ids=[a["id"] for a in batch],
                documents=documents,
                embeddings=embeddings.tolist(),
                metadatas=[{
                    "title": a.get("title", ""),
                    "category": a.get("category", ""),
                } for a in batch]
            )

    def search(
        self,
        query: str,
        limit: int = 20,
        categories: Optional[List[str]] = None,
        exclude_id: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Search for similar articles.

        Returns list of dicts with id, score, and metadata.
        """
        query_embedding = self.embed_text(query)

        # Build where clause for category filter
        where_clause = None
        if categories:
            if len(categories) == 1:
                where_clause = {"category": categories[0]}
            else:
                where_clause = {"category": {"$in": categories}}

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=limit + (1 if exclude_id else 0),
            where=where_clause,
            include=["documents", "metadatas", "distances"]
        )

        # Convert to our format
        output = []
        if results and results["ids"] and results["ids"][0]:
            for i, article_id in enumerate(results["ids"][0]):
                if exclude_id and article_id == exclude_id:
                    continue

                # Convert distance to similarity score (cosine distance: 0 = identical)
                distance = results["distances"][0][i] if results["distances"] else 0
                score = 1.0 - (distance / 2.0)  # Convert to 0-1 similarity

                output.append({
                    "id": article_id,
                    "score": score,
                    "document": results["documents"][0][i] if results["documents"] else "",
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                })

        return output[:limit]

    def get_count(self) -> int:
        """Get the number of indexed documents."""
        return self.collection.count()

    def clear(self):
        """Clear all indexed documents."""
        if self._client:
            self._client.delete_collection("knowledge_articles")
            self._collection = None
