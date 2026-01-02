"""Browse and category listing endpoints."""
from typing import Optional
from fastapi import APIRouter, Request, Query
from fastapi.responses import HTMLResponse

from ..config import settings
from ..services.database import Database

router = APIRouter(tags=["browse"])
db = Database()


@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Home page with category overview."""
    categories = []
    counts = db.get_category_counts()

    for slug, name in settings.domain_names.items():
        categories.append({
            "slug": slug,
            "name": name,
            "count": counts.get(slug, 0),
        })

    # Sort by count descending
    categories.sort(key=lambda x: x["count"], reverse=True)

    total = sum(c["count"] for c in categories)

    return request.app.state.templates.TemplateResponse(
        "home.html",
        {
            "request": request,
            "categories": categories,
            "total_articles": total,
        }
    )


@router.get("/browse/{category}", response_class=HTMLResponse)
async def browse_category(
    request: Request,
    category: str,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
):
    """Browse articles in a category."""
    offset = (page - 1) * per_page
    articles = db.get_articles_by_category(category, limit=per_page, offset=offset)

    # Get total count for pagination
    counts = db.get_category_counts()
    total = counts.get(category, 0)
    total_pages = (total + per_page - 1) // per_page

    category_name = settings.domain_names.get(category, category)

    return request.app.state.templates.TemplateResponse(
        "browse.html",
        {
            "request": request,
            "category": category,
            "category_name": category_name,
            "articles": articles,
            "page": page,
            "per_page": per_page,
            "total": total,
            "total_pages": total_pages,
        }
    )


@router.get("/api/categories")
async def list_categories():
    """API endpoint to list all categories with counts."""
    categories = []
    counts = db.get_category_counts()

    for slug, name in settings.domain_names.items():
        categories.append({
            "slug": slug,
            "name": name,
            "count": counts.get(slug, 0),
        })

    return {"categories": categories, "total": sum(c["count"] for c in categories)}


@router.get("/topics", response_class=HTMLResponse)
async def topics_page(
    request: Request,
    category: Optional[str] = Query(None, description="Filter by category"),
):
    """Topics overview page."""
    categories = []
    counts = db.get_category_counts()

    for slug, name in settings.domain_names.items():
        categories.append({
            "slug": slug,
            "name": name,
            "count": counts.get(slug, 0),
        })

    # Get topics
    topics = db.get_topics(category=category)

    # Add category names to topics
    for topic in topics:
        topic["category_name"] = settings.domain_names.get(topic["category"], topic["category"])

    return request.app.state.templates.TemplateResponse(
        "topics.html",
        {
            "request": request,
            "categories": categories,
            "topics": topics,
            "selected_category": category,
            "total_topics": len(topics),
        }
    )


@router.get("/topic/{topic_id}", response_class=HTMLResponse)
async def view_topic(request: Request, topic_id: str):
    """View a single topic with its articles."""
    topic = db.get_topic(topic_id)
    if not topic:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Topic not found")

    articles = db.get_articles_by_topic(topic_id)
    topic["category_name"] = settings.domain_names.get(topic["category"], topic["category"])

    # Get categories for nav
    categories = []
    counts = db.get_category_counts()
    for slug, name in settings.domain_names.items():
        categories.append({"slug": slug, "name": name, "count": counts.get(slug, 0)})

    return request.app.state.templates.TemplateResponse(
        "topic.html",
        {
            "request": request,
            "topic": topic,
            "articles": articles,
            "categories": categories,
        }
    )


@router.get("/api/topics")
async def list_topics(category: Optional[str] = Query(None)):
    """API endpoint to list all topics."""
    topics = db.get_topics(category=category)

    # Add category names
    for topic in topics:
        topic["category_name"] = settings.domain_names.get(topic["category"], topic["category"])

    return {"topics": topics, "total": len(topics)}
