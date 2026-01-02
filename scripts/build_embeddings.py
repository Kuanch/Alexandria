#!/usr/bin/env python3
"""Build semantic search embeddings for all articles."""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.database import Database
from app.services.semantic_search import SemanticSearchService
from app.config import settings


def main():
    """Build embeddings for all articles."""
    print("Building semantic search embeddings...")
    print(f"Using model: {settings.embedding_model}")

    # Get all articles from database
    db = Database()
    total = db.get_total_count()

    if total == 0:
        print("No articles in database. Run init_db.py first.")
        return 1

    print(f"Found {total} articles")

    # Initialize semantic search service
    semantic = SemanticSearchService()

    # Get all articles
    with db.get_connection() as conn:
        rows = conn.execute("SELECT * FROM articles").fetchall()
        articles = [dict(row) for row in rows]

    # Index in batches
    batch_size = 100
    print(f"Indexing in batches of {batch_size}...")

    for i in range(0, len(articles), batch_size):
        batch = articles[i:i + batch_size]
        semantic.index_batch(batch, batch_size=batch_size)
        print(f"  Indexed {min(i + batch_size, len(articles))}/{len(articles)}")

    print(f"\nEmbeddings built. Total indexed: {semantic.get_count()}")
    print(f"ChromaDB stored at: {settings.chroma_db_path}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
