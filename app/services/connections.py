"""Service for finding related articles using multiple signals."""
import re
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

from ..config import settings
from .database import Database


@dataclass
class ConnectionScore:
    """Score for a potential connection."""
    article_id: str
    semantic_score: float = 0.0
    keyword_score: float = 0.0
    category_score: float = 0.0
    final_score: float = 0.0


class ConnectionService:
    """Find related articles using semantic, keyword, and category signals."""

    # Common stopwords for keyword extraction
    STOPWORDS = {
        'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
        'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
        'should', 'may', 'might', 'can', 'this', 'that', 'these', 'those',
        'what', 'which', 'who', 'whom', 'when', 'where', 'why', 'how',
        'and', 'or', 'but', 'if', 'then', 'else', 'for', 'of', 'to', 'from',
        'with', 'without', 'about', 'into', 'through', 'during', 'before',
        'after', 'above', 'below', 'between', 'under', 'over', 'again',
        'further', 'once', 'here', 'there', 'all', 'each', 'few', 'more',
        'most', 'other', 'some', 'such', 'only', 'same', 'than', 'too',
        'very', 'just', 'also', 'now', 'not', 'no', 'yes',
    }

    def __init__(
        self,
        db: Optional[Database] = None,
        semantic_service=None,
        keyword_service=None,
    ):
        self.db = db or Database()
        self.semantic = semantic_service
        self.keyword = keyword_service

    def find_related(
        self,
        article: Dict[str, Any],
        limit: int = 5,
        weights: Optional[Dict[str, float]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Find related articles using multiple signals.

        Args:
            article: The source article dict
            limit: Number of related articles to return
            weights: Optional custom weights for scoring

        Returns:
            List of related article dicts with scores
        """
        weights = weights or {
            "semantic": settings.semantic_weight,
            "keyword": settings.keyword_weight,
            "category": 0.2,
        }

        candidates: Dict[str, ConnectionScore] = {}
        article_id = article["id"]
        article_category = article.get("category", "")

        # 1. Semantic similarity (if service available)
        if self.semantic:
            query = f"{article.get('title', '')} {article.get('original_question', '') or ''}"
            try:
                semantic_results = self.semantic.search(
                    query=query,
                    limit=20,
                    exclude_id=article_id,
                )
                for result in semantic_results:
                    rid = result["id"]
                    if rid not in candidates:
                        candidates[rid] = ConnectionScore(article_id=rid)
                    candidates[rid].semantic_score = result.get("score", 0)
            except Exception as e:
                print(f"Semantic search error: {e}")

        # 2. Keyword overlap
        if self.keyword:
            keywords = self._extract_keywords(article)
            if keywords:
                try:
                    keyword_results = self.keyword.search_by_terms(
                        terms=keywords,
                        limit=20,
                        exclude_id=article_id,
                    )
                    for result in keyword_results:
                        rid = result["id"]
                        if rid not in candidates:
                            candidates[rid] = ConnectionScore(article_id=rid)
                        candidates[rid].keyword_score = result.get("score", 0)
                except Exception as e:
                    print(f"Keyword search error: {e}")

        # 3. Category bonus
        for cid, score in candidates.items():
            # Get the candidate's category from DB
            candidate_article = self.db.get_article(cid)
            if candidate_article and candidate_article.get("category") == article_category:
                score.category_score = 1.0

        # 4. Calculate final scores
        for score in candidates.values():
            score.final_score = (
                score.semantic_score * weights.get("semantic", 0.5) +
                score.keyword_score * weights.get("keyword", 0.3) +
                score.category_score * weights.get("category", 0.2)
            )

        # 5. Sort and return top N
        sorted_candidates = sorted(
            candidates.values(),
            key=lambda x: x.final_score,
            reverse=True
        )[:limit]

        # Convert to full article info
        results = []
        for conn in sorted_candidates:
            article_data = self.db.get_article(conn.article_id)
            if article_data:
                results.append({
                    "id": conn.article_id,
                    "title": article_data.get("title", ""),
                    "category": article_data.get("category", ""),
                    "category_name": article_data.get("category_name", ""),
                    "similarity_score": conn.final_score,
                    "connection_type": self._get_connection_type(conn),
                })

        return results

    def _extract_keywords(self, article: Dict[str, Any]) -> List[str]:
        """Extract important terms from an article."""
        text = f"{article.get('title', '')} {article.get('original_question', '') or ''}"

        # Extract words (including Chinese)
        words = re.findall(r'[\w\u4e00-\u9fff]+', text.lower())

        # Filter stopwords and short words
        keywords = [
            w for w in words
            if w not in self.STOPWORDS and (len(w) >= 3 or '\u4e00' <= w[0] <= '\u9fff')
        ]

        # Return unique keywords (preserving order)
        seen = set()
        unique = []
        for kw in keywords:
            if kw not in seen:
                seen.add(kw)
                unique.append(kw)

        return unique[:10]

    def _get_connection_type(self, conn: ConnectionScore) -> str:
        """Determine the primary connection type."""
        if conn.semantic_score > 0 and conn.keyword_score > 0:
            return "both"
        elif conn.semantic_score > conn.keyword_score:
            return "semantic"
        elif conn.keyword_score > 0:
            return "keyword"
        else:
            return "category"

    def precompute_connections(self, limit_per_article: int = 5):
        """Pre-compute and store connections for all articles."""
        with self.db.get_connection() as conn:
            # Get all articles
            rows = conn.execute("SELECT * FROM articles").fetchall()
            articles = [dict(row) for row in rows]

        # Compute connections for each article
        for article in articles:
            related = self.find_related(article, limit=limit_per_article)

            # Store in database
            with self.db.get_connection() as conn:
                for rel in related:
                    conn.execute("""
                        INSERT OR REPLACE INTO article_connections
                        (source_id, target_id, score, connection_type)
                        VALUES (?, ?, ?, ?)
                    """, (
                        article["id"],
                        rel["id"],
                        rel["similarity_score"],
                        rel["connection_type"],
                    ))
                conn.commit()

    def get_precomputed(self, article_id: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Get pre-computed connections for an article."""
        with self.db.get_connection() as conn:
            rows = conn.execute("""
                SELECT c.target_id, c.score, c.connection_type, a.*
                FROM article_connections c
                JOIN articles a ON c.target_id = a.id
                WHERE c.source_id = ?
                ORDER BY c.score DESC
                LIMIT ?
            """, (article_id, limit)).fetchall()

            return [{
                "id": row["target_id"],
                "title": row["title"],
                "category": row["category"],
                "category_name": row["category_name"],
                "similarity_score": row["score"],
                "connection_type": row["connection_type"],
            } for row in rows]
