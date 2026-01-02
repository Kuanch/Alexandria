"""Application configuration settings."""
from pathlib import Path
from typing import Optional
import yaml
from pydantic_settings import BaseSettings


def load_parameters(config_path: Optional[Path] = None) -> dict:
    """Load parameters from YAML file."""
    if config_path is None:
        config_path = Path(__file__).parent.parent / "config" / "parameters.yaml"

    if config_path.exists():
        with open(config_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    return {}


class Settings(BaseSettings):
    """Application settings with defaults for local development."""

    # Application info
    app_name: str = "Knowledge Map"
    app_version: str = "0.1.0"
    debug: bool = True

    # Paths
    base_dir: Path = Path(__file__).parent.parent
    knowledge_base_path: Path = base_dir / "knowledge_base"
    extracted_json_path: Path = base_dir / "data" / "all_extracted.json"
    data_dir: Path = base_dir / "data"
    sqlite_db_path: Path = data_dir / "knowledge.db"
    chroma_db_path: Path = data_dir / "chroma"

    # Search settings
    embedding_model: str = "sentence-transformers/LaBSE"
    search_default_limit: int = 20
    related_articles_count: int = 5

    # Hybrid search weights
    semantic_weight: float = 0.6
    keyword_weight: float = 0.4

    # Bubble map settings
    similarity_threshold: float = 0.7
    top_n_conversations: int = 20
    max_connections_per_article: int = 5

    # Server
    host: str = "127.0.0.1"
    port: int = 8000

    # Domain mappings
    domain_names: dict = {
        "01_programming": "Programming",
        "02_economics_politics": "Economics & Politics",
        "03_investment": "Investment",
        "04_health": "Health",
        "05_science": "Science",
        "06_philosophy": "Philosophy",
        "07_military": "Military",
        "08_general": "General",
    }

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()

# Load parameters from YAML and override settings
_params = load_parameters()
if _params:
    if "bubble_map" in _params:
        bm = _params["bubble_map"]
        if "similarity_threshold" in bm:
            settings.similarity_threshold = bm["similarity_threshold"]
        if "top_n_conversations" in bm:
            settings.top_n_conversations = bm["top_n_conversations"]
        if "max_connections_per_article" in bm:
            settings.max_connections_per_article = bm["max_connections_per_article"]
    if "search" in _params:
        s = _params["search"]
        if "semantic_weight" in s:
            settings.semantic_weight = s["semantic_weight"]
        if "keyword_weight" in s:
            settings.keyword_weight = s["keyword_weight"]
        if "default_limit" in s:
            settings.search_default_limit = s["default_limit"]
    if "related" in _params:
        r = _params["related"]
        if "count" in r:
            settings.related_articles_count = r["count"]

# Ensure data directory exists
settings.data_dir.mkdir(parents=True, exist_ok=True)
