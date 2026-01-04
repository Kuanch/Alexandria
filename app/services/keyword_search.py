"""Keyword search using SQLite FTS5."""
import re
from typing import List, Optional, Dict, Any

from ..config import settings
from .database import Database


class KeywordSearchService:
    """Full-text search using SQLite FTS5."""

    def __init__(self, db: Optional[Database] = None):
        self.db = db or Database()

    def search(
        self,
        query: str,
        categories: Optional[List[str]] = None,
        limit: int = 20,
        offset: int = 0,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Search articles using FTS5.

        Returns list of dicts with article data and relevance score.
        """
        # Clean and prepare query for FTS5
        fts_query = self._prepare_query(query)

        if not fts_query:
            return []

        with self.db.get_connection() as conn:
            # Build query with optional filters
            conditions = ["articles_fts MATCH ?"]
            params = [fts_query]

            if categories:
                placeholders = ",".join("?" * len(categories))
                conditions.append(f"a.category IN ({placeholders})")
                params.extend(categories)

            if date_from:
                conditions.append("a.created_date >= ?")
                params.append(date_from)

            if date_to:
                conditions.append("a.created_date <= ?")
                params.append(date_to)

            where_clause = " AND ".join(conditions)
            sql = f"""
                SELECT
                    a.*,
                    bm25(articles_fts, 1, 2, 3, 5) as score,
                    snippet(articles_fts, 3, '<mark>', '</mark>', '...', 32) as snippet
                FROM articles_fts fts
                JOIN articles a ON fts.id = a.id
                WHERE {where_clause}
                ORDER BY score
                LIMIT ? OFFSET ?
            """
            params.extend([limit, offset])

            try:
                rows = conn.execute(sql, params).fetchall()
                results = []
                for row in rows:
                    result = dict(row)
                    # Normalize BM25 score (it's negative, lower is better)
                    # Convert to 0-1 scale where higher is better
                    raw_score = result.get("score", 0)
                    result["score"] = 1.0 / (1.0 + abs(raw_score))
                    results.append(result)
                return results
            except Exception as e:
                # FTS query error - return empty results
                print(f"FTS search error: {e}")
                return []

    def _prepare_query(self, query: str) -> str:
        """Prepare a query string for FTS5."""
        # Remove special FTS characters that could cause syntax errors
        query = re.sub(r'[^\w\s\u4e00-\u9fff]', ' ', query)

        # Split into terms
        terms = query.strip().split()

        if not terms:
            return ""

        # For single word, just return it
        if len(terms) == 1:
            return terms[0]

        # For multiple words, use implicit AND (just space-separated)
        # FTS5 treats space-separated terms as AND by default
        return " ".join(terms)

    def search_by_terms(
        self,
        terms: List[str],
        limit: int = 20,
        exclude_id: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Search by a list of terms (for related articles)."""
        if not terms:
            return []

        query = " OR ".join(terms[:10])  # Limit to 10 terms

        results = self.search(query, limit=limit + 1)

        # Filter out the excluded article
        if exclude_id:
            results = [r for r in results if r["id"] != exclude_id]

        return results[:limit]

    def get_count(
        self,
        query: str,
        categories: Optional[List[str]] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
    ) -> int:
        """Get total count of matching articles."""
        fts_query = self._prepare_query(query)
        if not fts_query:
            return 0

        with self.db.get_connection() as conn:
            conditions = ["articles_fts MATCH ?"]
            params = [fts_query]

            if categories:
                placeholders = ",".join("?" * len(categories))
                conditions.append(f"a.category IN ({placeholders})")
                params.extend(categories)

            if date_from:
                conditions.append("a.created_date >= ?")
                params.append(date_from)

            if date_to:
                conditions.append("a.created_date <= ?")
                params.append(date_to)

            where_clause = " AND ".join(conditions)
            sql = f"""
                SELECT COUNT(*) as count
                FROM articles_fts fts
                JOIN articles a ON fts.id = a.id
                WHERE {where_clause}
            """

            try:
                row = conn.execute(sql, params).fetchone()
                return row["count"] if row else 0
            except Exception:
                return 0
