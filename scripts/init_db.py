#!/usr/bin/env python3
"""Initialize the database and index all articles."""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.database import Database
from app.services.indexer import Indexer
from app.config import settings


def main():
    """Initialize and populate the database."""
    print("Initializing database...")

    # Create database
    db = Database()
    print(f"Database created at: {settings.sqlite_db_path}")

    # Index articles
    indexer = Indexer(db=db)

    print(f"Loading articles from: {settings.extracted_json_path}")
    try:
        count = indexer.load_from_json()
        print(f"Indexed {count} articles")
    except FileNotFoundError:
        print(f"Error: JSON file not found at {settings.extracted_json_path}")
        return 1
    except Exception as e:
        print(f"Error: {e}")
        return 1

    # Show stats
    stats = indexer.get_stats()
    print("\nDatabase statistics:")
    print(f"  Total articles: {stats['total_articles']}")
    print("\n  By category:")
    for cat, count in sorted(stats['categories'].items()):
        name = settings.domain_names.get(cat, cat)
        print(f"    {name}: {count}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
