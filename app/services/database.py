"""SQLite database with FTS5 for full-text search."""
import sqlite3
from pathlib import Path
from typing import Optional, List, Dict, Any
from contextlib import contextmanager

from ..config import settings


class Database:
    """SQLite database manager with FTS5 support."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or settings.sqlite_db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self):
        """Initialize database schema."""
        with self.get_connection() as conn:
            # Main articles table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS articles (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    summary_title TEXT,
                    original_question TEXT,
                    explanation TEXT NOT NULL,
                    confidence TEXT,
                    source_conversation TEXT,
                    conversation_id TEXT,
                    category TEXT NOT NULL,
                    category_name TEXT NOT NULL,
                    topic_id TEXT,
                    file_path TEXT,
                    word_count INTEGER DEFAULT 0,
                    created_date TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Add conversation_id column if it doesn't exist (migration)
            try:
                conn.execute("ALTER TABLE articles ADD COLUMN conversation_id TEXT")
            except sqlite3.OperationalError:
                pass  # Column already exists

            # Add created_date column if it doesn't exist (migration)
            try:
                conn.execute("ALTER TABLE articles ADD COLUMN created_date TEXT")
            except sqlite3.OperationalError:
                pass  # Column already exists

            # Topics table for clustering related articles
            conn.execute("""
                CREATE TABLE IF NOT EXISTS topics (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    description TEXT,
                    category TEXT NOT NULL,
                    article_count INTEGER DEFAULT 0,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # FTS5 virtual table for full-text search
            conn.execute("""
                CREATE VIRTUAL TABLE IF NOT EXISTS articles_fts USING fts5(
                    id,
                    title,
                    original_question,
                    explanation,
                    content=articles,
                    content_rowid=rowid,
                    tokenize='porter unicode61'
                )
            """)

            # Triggers to keep FTS in sync
            conn.execute("""
                CREATE TRIGGER IF NOT EXISTS articles_ai AFTER INSERT ON articles BEGIN
                    INSERT INTO articles_fts(rowid, id, title, original_question, explanation)
                    VALUES (new.rowid, new.id, new.title, new.original_question, new.explanation);
                END
            """)

            conn.execute("""
                CREATE TRIGGER IF NOT EXISTS articles_ad AFTER DELETE ON articles BEGIN
                    INSERT INTO articles_fts(articles_fts, rowid, id, title, original_question, explanation)
                    VALUES ('delete', old.rowid, old.id, old.title, old.original_question, old.explanation);
                END
            """)

            conn.execute("""
                CREATE TRIGGER IF NOT EXISTS articles_au AFTER UPDATE ON articles BEGIN
                    INSERT INTO articles_fts(articles_fts, rowid, id, title, original_question, explanation)
                    VALUES ('delete', old.rowid, old.id, old.title, old.original_question, old.explanation);
                    INSERT INTO articles_fts(rowid, id, title, original_question, explanation)
                    VALUES (new.rowid, new.id, new.title, new.original_question, new.explanation);
                END
            """)

            # Categories summary table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS categories (
                    slug TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    article_count INTEGER DEFAULT 0,
                    description TEXT
                )
            """)

            # Pre-computed connections table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS article_connections (
                    source_id TEXT NOT NULL,
                    target_id TEXT NOT NULL,
                    score REAL NOT NULL,
                    connection_type TEXT,
                    PRIMARY KEY (source_id, target_id)
                )
            """)

            # Indexes
            conn.execute("CREATE INDEX IF NOT EXISTS idx_articles_category ON articles(category)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_articles_topic ON articles(topic_id)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_articles_conversation ON articles(conversation_id)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_connections_source ON article_connections(source_id, score DESC)")

            conn.commit()

    @contextmanager
    def get_connection(self):
        """Get a database connection with context management."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def insert_article(self, article: Dict[str, Any]) -> bool:
        """Insert or replace an article."""
        with self.get_connection() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO articles
                (id, title, original_question, explanation, confidence,
                 source_conversation, conversation_id, category, category_name,
                 file_path, word_count, created_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                article["id"],
                article["title"],
                article.get("original_question"),
                article["explanation"],
                article.get("confidence"),
                article.get("source_conversation"),
                article.get("conversation_id"),
                article["category"],
                article["category_name"],
                article.get("file_path"),
                article.get("word_count", 0),
                article.get("created_date"),
            ))
            conn.commit()
            return True

    def get_article(self, article_id: str) -> Optional[Dict[str, Any]]:
        """Get a single article by ID."""
        with self.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM articles WHERE id = ?", (article_id,)
            ).fetchone()
            return dict(row) if row else None

    def get_articles_by_category(
        self, category: str, limit: int = 50, offset: int = 0
    ) -> List[Dict[str, Any]]:
        """Get articles in a category with pagination."""
        with self.get_connection() as conn:
            rows = conn.execute(
                """SELECT * FROM articles
                   WHERE category = ?
                   ORDER BY id
                   LIMIT ? OFFSET ?""",
                (category, limit, offset)
            ).fetchall()
            return [dict(row) for row in rows]

    def get_category_counts(self) -> Dict[str, int]:
        """Get article counts by category."""
        with self.get_connection() as conn:
            rows = conn.execute(
                "SELECT category, COUNT(*) as count FROM articles GROUP BY category"
            ).fetchall()
            return {row["category"]: row["count"] for row in rows}

    def update_category_stats(self):
        """Update the categories summary table."""
        counts = self.get_category_counts()
        with self.get_connection() as conn:
            for slug, count in counts.items():
                name = settings.domain_names.get(slug, slug)
                conn.execute("""
                    INSERT OR REPLACE INTO categories (slug, name, article_count)
                    VALUES (?, ?, ?)
                """, (slug, name, count))
            conn.commit()

    def get_total_count(self) -> int:
        """Get total article count."""
        with self.get_connection() as conn:
            row = conn.execute("SELECT COUNT(*) as count FROM articles").fetchone()
            return row["count"] if row else 0

    def clear_all(self):
        """Clear all data (for reindexing)."""
        with self.get_connection() as conn:
            conn.execute("DELETE FROM articles")
            conn.execute("DELETE FROM categories")
            conn.execute("DELETE FROM article_connections")
            conn.execute("DELETE FROM topics")
            conn.commit()

    def update_summary_title(self, article_id: str, summary_title: str) -> bool:
        """Update the summary title for an article."""
        with self.get_connection() as conn:
            conn.execute(
                "UPDATE articles SET summary_title = ? WHERE id = ?",
                (summary_title, article_id)
            )
            conn.commit()
            return True

    def update_article_topic(self, article_id: str, topic_id: str) -> bool:
        """Assign an article to a topic."""
        with self.get_connection() as conn:
            conn.execute(
                "UPDATE articles SET topic_id = ? WHERE id = ?",
                (topic_id, article_id)
            )
            conn.commit()
            return True

    def insert_topic(self, topic: Dict[str, Any]) -> bool:
        """Insert or update a topic."""
        with self.get_connection() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO topics
                (id, name, description, category, article_count)
                VALUES (?, ?, ?, ?, ?)
            """, (
                topic["id"],
                topic["name"],
                topic.get("description"),
                topic["category"],
                topic.get("article_count", 0),
            ))
            conn.commit()
            return True

    def get_topics(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get all topics, optionally filtered by category."""
        with self.get_connection() as conn:
            if category:
                rows = conn.execute(
                    """SELECT * FROM topics WHERE category = ?
                       ORDER BY article_count DESC""",
                    (category,)
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM topics ORDER BY article_count DESC"
                ).fetchall()
            return [dict(row) for row in rows]

    def get_topic(self, topic_id: str) -> Optional[Dict[str, Any]]:
        """Get a single topic by ID."""
        with self.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM topics WHERE id = ?", (topic_id,)
            ).fetchone()
            return dict(row) if row else None

    def get_articles_by_topic(self, topic_id: str) -> List[Dict[str, Any]]:
        """Get all articles in a topic."""
        with self.get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM articles WHERE topic_id = ? ORDER BY id",
                (topic_id,)
            ).fetchall()
            return [dict(row) for row in rows]

    def get_articles_without_summary(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get articles that don't have a summary_title yet."""
        with self.get_connection() as conn:
            rows = conn.execute(
                """SELECT * FROM articles
                   WHERE summary_title IS NULL OR summary_title = ''
                   LIMIT ?""",
                (limit,)
            ).fetchall()
            return [dict(row) for row in rows]

    def get_articles_without_topic(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get articles that don't have a topic assigned."""
        with self.get_connection() as conn:
            rows = conn.execute(
                """SELECT * FROM articles
                   WHERE topic_id IS NULL OR topic_id = ''
                   LIMIT ?""",
                (limit,)
            ).fetchall()
            return [dict(row) for row in rows]

    def get_articles_by_conversation(self, conversation_id: str) -> List[Dict[str, Any]]:
        """Get all articles in a conversation, ordered by ID."""
        with self.get_connection() as conn:
            rows = conn.execute(
                """SELECT * FROM articles
                   WHERE conversation_id = ?
                   ORDER BY id""",
                (conversation_id,)
            ).fetchall()
            return [dict(row) for row in rows]
