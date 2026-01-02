"""Application configuration settings."""
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with defaults for local development."""

    # Application info
    app_name: str = "Knowledge Map"
    app_version: str = "0.1.0"
    debug: bool = True

    # Paths
    base_dir: Path = Path(__file__).parent.parent
    knowledge_base_path: Path = base_dir / "knowledge_base"
    extracted_json_path: Path = base_dir / "extracted" / "all_extracted.json"
    data_dir: Path = base_dir / "data"
    sqlite_db_path: Path = data_dir / "knowledge.db"
    chroma_db_path: Path = data_dir / "chroma"

    # Search settings
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    search_default_limit: int = 20
    related_articles_count: int = 5

    # Hybrid search weights
    semantic_weight: float = 0.6
    keyword_weight: float = 0.4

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

# Ensure data directory exists
settings.data_dir.mkdir(parents=True, exist_ok=True)
