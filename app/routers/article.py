"""Article view endpoints."""
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import HTMLResponse

from ..config import settings
from ..services.database import Database
from ..services.connections import ConnectionService

router = APIRouter(tags=["article"])
db = Database()


@router.get("/article/{article_id}", response_class=HTMLResponse)
async def view_article(request: Request, article_id: str):
    """View a single article with related articles."""
    article = db.get_article(article_id)

    if not article:
        raise HTTPException(status_code=404, detail="Article not found")

    # Get related articles (from pre-computed or compute on the fly)
    connection_service = ConnectionService(db=db)
    related = connection_service.get_precomputed(article_id, limit=5)

    # If no pre-computed, try to compute (without semantic for speed)
    if not related:
        from ..services.keyword_search import KeywordSearchService
        keyword_service = KeywordSearchService(db=db)
        connection_service.keyword = keyword_service
        related = connection_service.find_related(article, limit=5)

    # Get prev/next in category
    prev_article = None
    next_article = None
    category_articles = db.get_articles_by_category(article["category"], limit=1000)
    for i, a in enumerate(category_articles):
        if a["id"] == article_id:
            if i > 0:
                prev_article = category_articles[i - 1]["id"]
            if i < len(category_articles) - 1:
                next_article = category_articles[i + 1]["id"]
            break

    return request.app.state.templates.TemplateResponse(
        "article.html",
        {
            "request": request,
            "article": article,
            "related": related,
            "prev_article": prev_article,
            "next_article": next_article,
        }
    )


@router.get("/api/article/{article_id}")
async def get_article_api(article_id: str):
    """API endpoint to get article data."""
    article = db.get_article(article_id)

    if not article:
        raise HTTPException(status_code=404, detail="Article not found")

    return article


@router.get("/conversation/{conversation_id}", response_class=HTMLResponse)
async def view_conversation(request: Request, conversation_id: str):
    """View all articles in a conversation."""
    # First try to find articles by conversation_id
    articles = db.get_articles_by_conversation(conversation_id)

    # If not found, the conversation_id might actually be an article ID (fallback case)
    if not articles:
        single_article = db.get_article(conversation_id)
        if single_article:
            articles = [single_article]

    if not articles:
        raise HTTPException(status_code=404, detail="Conversation not found")

    # Get conversation title from first article
    title = articles[0].get("source_conversation") or articles[0].get("title", "Conversation")

    # Get category info
    category = articles[0].get("category", "")
    category_name = articles[0].get("category_name", "")

    # Get date range
    dates = [a.get("created_date") for a in articles if a.get("created_date")]
    date_range = None
    if dates:
        dates = sorted(dates)
        if dates[0] == dates[-1]:
            date_range = dates[0]
        else:
            date_range = f"{dates[0]} to {dates[-1]}"

    return request.app.state.templates.TemplateResponse(
        "conversation.html",
        {
            "request": request,
            "conversation_id": conversation_id,
            "title": title,
            "articles": articles,
            "category": category,
            "category_name": category_name,
            "date_range": date_range,
        }
    )
