"""Indexer service to load data from JSON into the database."""
import json
import re
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

from ..config import settings
from .database import Database


class Indexer:
    """Service to index knowledge articles from JSON."""

    def __init__(self, db: Optional[Database] = None):
        self.db = db or Database()

    def load_from_json(self, json_path: Optional[Path] = None) -> int:
        """Load articles from the extracted JSON file."""
        json_path = json_path or settings.extracted_json_path

        if not json_path.exists():
            raise FileNotFoundError(f"JSON file not found: {json_path}")

        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Handle different JSON structures
        if isinstance(data, dict):
            # Check for nested structure with metadata
            if "items" in data:
                items = data["items"]
            elif "knowledge_items" in data:
                items = data["knowledge_items"]
            else:
                # Assume it's a dict of items keyed by ID
                items = list(data.values())
        elif isinstance(data, list):
            items = data
        else:
            raise ValueError(f"Unexpected JSON structure: {type(data)}")

        count = 0
        for item in items:
            article = self._normalize_item(item)
            if article:
                self.db.insert_article(article)
                count += 1

        # Update category statistics
        self.db.update_category_stats()

        return count

    def _normalize_item(self, item: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Normalize an item from the JSON to our schema."""
        # Skip if missing required fields
        if not item.get("id") or not item.get("title"):
            return None

        # Get or infer category
        category = item.get("suggested_domain") or item.get("category") or "08_general"
        category = self._normalize_category(category)
        category_name = settings.domain_names.get(category, category)

        # Calculate word count
        explanation = item.get("explanation", "") or ""
        word_count = len(re.findall(r'\w+', explanation))

        # Handle source_conversation - could be string or dict
        source_conv = item.get("source_conversation")
        conversation_id = None
        created_date = None
        if isinstance(source_conv, dict):
            conversation_id = source_conv.get("conversation_id")
            # Extract and convert create_time to YYYY-MM-DD
            create_time = source_conv.get("create_time")
            if create_time:
                try:
                    created_date = datetime.fromtimestamp(create_time).strftime("%Y-%m-%d")
                except (ValueError, OSError):
                    pass  # Invalid timestamp
            source_conv = source_conv.get("title", "")
        elif not isinstance(source_conv, str):
            source_conv = None

        # Handle confidence - could be string or other type
        confidence = item.get("confidence")
        if not isinstance(confidence, str):
            confidence = str(confidence) if confidence else None

        return {
            "id": item["id"],
            "title": item["title"],
            "original_question": item.get("original_question"),
            "explanation": explanation,
            "confidence": confidence,
            "source_conversation": source_conv,
            "conversation_id": conversation_id,
            "category": category,
            "category_name": category_name,
            "file_path": item.get("file_path"),
            "word_count": word_count,
            "created_date": created_date,
        }

    def _normalize_category(self, category: str) -> str:
        """Normalize category name to slug format."""
        # Already in correct format
        if category.startswith("0") and "_" in category:
            return category

        # Map common variations
        category_map = {
            "programming": "01_programming",
            "computer science": "01_programming",
            "economics": "02_economics_politics",
            "politics": "02_economics_politics",
            "investment": "03_investment",
            "finance": "03_investment",
            "health": "04_health",
            "science": "05_science",
            "philosophy": "06_philosophy",
            "military": "07_military",
            "general": "08_general",
        }

        normalized = category.lower().strip()
        return category_map.get(normalized, "08_general")

    def reindex_all(self) -> int:
        """Clear and rebuild the entire index."""
        self.db.clear_all()
        return self.load_from_json()

    def get_stats(self) -> Dict[str, Any]:
        """Get indexing statistics."""
        return {
            "total_articles": self.db.get_total_count(),
            "categories": self.db.get_category_counts(),
        }
