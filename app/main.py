"""FastAPI application entry point."""
import re
from contextlib import asynccontextmanager
from pathlib import Path

import markdown
from markupsafe import Markup
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .config import settings
from .routers import browse_router, search_router, article_router, bubble_map_router
from .services.database import Database
from .services.indexer import Indexer


def markdown_filter(text: str) -> Markup:
    """Convert Markdown text to HTML with proper formatting."""
    if not text:
        return Markup("")

    # Clean up remaining artifacts
    # Remove unicode citation markers
    text = re.sub(r'[\ue200-\ue2ff]+', '', text)
    text = re.sub(r'cite\d*', '', text)

    # Convert Markdown to HTML
    md = markdown.Markdown(
        extensions=[
            'nl2br',           # Convert newlines to <br>
            'fenced_code',     # ```code blocks```
            'tables',          # Table support
            'sane_lists',      # Better list handling
        ]
    )
    html = md.convert(text)

    return Markup(html)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    print(f"Starting {settings.app_name} v{settings.app_version}")

    # Initialize database
    db = Database()
    app.state.db = db

    # Check if we need to index
    if db.get_total_count() == 0:
        print("Database is empty, indexing from JSON...")
        indexer = Indexer(db=db)
        try:
            count = indexer.load_from_json()
            print(f"Indexed {count} articles")
        except FileNotFoundError as e:
            print(f"Warning: Could not find JSON file: {e}")
        except Exception as e:
            print(f"Error indexing: {e}")

    # Store category info for templates
    app.state.categories = [
        {"slug": slug, "name": name, "count": db.get_category_counts().get(slug, 0)}
        for slug, name in settings.domain_names.items()
    ]

    # Setup templates
    templates_dir = Path(__file__).parent / "templates"
    templates_dir.mkdir(exist_ok=True)
    templates = Jinja2Templates(directory=str(templates_dir))

    # Register custom filters
    templates.env.filters["markdown"] = markdown_filter

    app.state.templates = templates

    yield

    # Shutdown
    print("Shutting down...")


# Create app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
)

# Mount static files
static_dir = Path(__file__).parent.parent / "static"
static_dir.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# Include routers
app.include_router(browse_router)
app.include_router(search_router)
app.include_router(article_router)
app.include_router(bubble_map_router)


@app.get("/health")
async def health():
    """Health check endpoint."""
    db = app.state.db
    return {
        "status": "healthy",
        "app": settings.app_name,
        "version": settings.app_version,
        "articles": db.get_total_count(),
    }


@app.get("/api/stats")
async def stats():
    """Get database statistics."""
    db = app.state.db
    return {
        "total_articles": db.get_total_count(),
        "categories": db.get_category_counts(),
    }


@app.post("/api/reindex")
async def reindex():
    """Rebuild the entire index."""
    db = app.state.db
    indexer = Indexer(db=db)

    try:
        count = indexer.reindex_all()
        return {"status": "success", "indexed": count}
    except Exception as e:
        return {"status": "error", "message": str(e)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )
