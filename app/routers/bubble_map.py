"""Bubble map visualization endpoints."""
from typing import Optional, List
from fastapi import APIRouter, Request, Query
from fastapi.responses import HTMLResponse

from ..config import settings
from ..services.database import Database
from ..services.semantic_search import SemanticSearchService

router = APIRouter(tags=["bubble_map"])
db = Database()
semantic_search = SemanticSearchService()


@router.get("/map", response_class=HTMLResponse)
async def bubble_map_page(request: Request):
    """Render the bubble map visualization page."""
    categories = []
    counts = db.get_category_counts()

    for slug, name in settings.domain_names.items():
        categories.append({
            "slug": slug,
            "name": name,
            "count": counts.get(slug, 0),
        })

    return request.app.state.templates.TemplateResponse(
        "bubble_map.html",
        {
            "request": request,
            "categories": categories,
            "similarity_threshold": settings.similarity_threshold,
            "top_n_conversations": settings.top_n_conversations,
        }
    )


@router.get("/api/map/data")
async def get_map_data(
    top_n: Optional[int] = Query(None, description="Number of top conversations to include"),
    threshold: Optional[float] = Query(None, description="Similarity threshold for connections"),
    category: Optional[str] = Query(None, description="Filter by category"),
    date_from: Optional[str] = Query(None, description="Filter from date (YYYY-MM-DD)"),
    date_to: Optional[str] = Query(None, description="Filter to date (YYYY-MM-DD)"),
):
    """
    Get bubble map data for D3.js visualization.

    Returns:
    - nodes: List of conversation and article nodes
    - links: List of connections between nodes based on similarity
    """
    # Use parameters from config if not provided
    top_n = top_n or settings.top_n_conversations
    threshold = threshold or settings.similarity_threshold

    # Get all articles with conversation_id
    with db.get_connection() as conn:
        conditions = ["conversation_id IS NOT NULL", "conversation_id != ''"]
        params = []

        if category:
            conditions.append("category = ?")
            params.append(category)

        if date_from:
            conditions.append("created_date >= ?")
            params.append(date_from)

        if date_to:
            conditions.append("created_date <= ?")
            params.append(date_to)

        query = f"""
            SELECT id, title, source_conversation, conversation_id, category, category_name,
                   explanation, word_count, created_date
            FROM articles
            WHERE {' AND '.join(conditions)}
        """
        rows = conn.execute(query, params).fetchall()
        articles = [dict(row) for row in rows]

    # Group articles by conversation
    conversations = {}
    for article in articles:
        conv_id = article["conversation_id"]
        if conv_id not in conversations:
            conversations[conv_id] = {
                "id": conv_id,
                "title": article["source_conversation"] or "Untitled Conversation",
                "articles": [],
                "article_count": 0,
            }
        conversations[conv_id]["articles"].append(article)
        conversations[conv_id]["article_count"] += 1

    # Sort by article count and take top N
    sorted_convs = sorted(
        conversations.values(),
        key=lambda x: x["article_count"],
        reverse=True
    )[:top_n]

    # Build nodes list
    nodes = []
    article_ids = []

    for conv in sorted_convs:
        # Add conversation node (parent bubble)
        nodes.append({
            "id": conv["id"],
            "type": "conversation",
            "title": conv["title"],
            "article_count": conv["article_count"],
            "size": 20 + conv["article_count"] * 5,  # Size based on article count
        })

        # Add article nodes (child bubbles)
        for article in conv["articles"]:
            nodes.append({
                "id": article["id"],
                "type": "article",
                "title": article["title"][:100],
                "conversation_id": conv["id"],
                "category": article["category"],
                "category_name": article["category_name"],
                "word_count": article["word_count"],
                "created_date": article.get("created_date"),
                "size": 10,
            })
            article_ids.append(article["id"])

    # Build links - parent-child relationships
    links = []
    for conv in sorted_convs:
        for article in conv["articles"]:
            links.append({
                "source": conv["id"],
                "target": article["id"],
                "type": "parent-child",
                "strength": 1.0,
            })

    # Build article_id -> conversation_id mapping
    article_to_conv = {}
    for conv in sorted_convs:
        for article in conv["articles"]:
            article_to_conv[article["id"]] = conv["id"]

    # Get similarity-based connections between articles from DIFFERENT conversations only
    if len(article_ids) > 1:
        similarity_links = _get_similarity_links(
            article_ids, article_to_conv, threshold, settings.max_connections_per_article
        )
        links.extend(similarity_links)

    return {
        "nodes": nodes,
        "links": links,
        "stats": {
            "total_conversations": len(sorted_convs),
            "total_articles": len(article_ids),
            "total_links": len(links),
            "similarity_threshold": threshold,
        }
    }


def _get_similarity_links(
    article_ids: List[str],
    article_to_conv: dict,
    threshold: float,
    max_per_article: int
) -> List[dict]:
    """Get similarity-based links between articles from DIFFERENT conversations."""
    links = []
    seen_pairs = set()

    # Get precomputed connections from database
    with db.get_connection() as conn:
        for article_id in article_ids:
            rows = conn.execute("""
                SELECT source_id, target_id, score, connection_type
                FROM article_connections
                WHERE source_id = ? AND score >= ?
                ORDER BY score DESC
                LIMIT ?
            """, (article_id, threshold, max_per_article)).fetchall()

            for row in rows:
                target_id = row["target_id"]
                if target_id not in article_ids:
                    continue

                # Skip if both articles are from the same conversation
                source_conv = article_to_conv.get(article_id)
                target_conv = article_to_conv.get(target_id)
                if source_conv and target_conv and source_conv == target_conv:
                    continue

                # Avoid duplicate links (A->B and B->A)
                pair = tuple(sorted([article_id, target_id]))
                if pair in seen_pairs:
                    continue
                seen_pairs.add(pair)

                links.append({
                    "source": article_id,
                    "target": target_id,
                    "type": "similarity",
                    "strength": row["score"],
                    "connection_type": row["connection_type"],
                })

    return links


@router.get("/api/map/article/{article_id}")
async def get_article_detail(article_id: str):
    """Get full article details for the side panel."""
    article = db.get_article(article_id)
    if not article:
        return {"error": "Article not found"}

    return {
        "id": article["id"],
        "title": article["title"],
        "original_question": article.get("original_question"),
        "explanation": article["explanation"],
        "category": article["category"],
        "category_name": article["category_name"],
        "source_conversation": article.get("source_conversation"),
        "conversation_id": article.get("conversation_id"),
        "word_count": article.get("word_count", 0),
        "created_date": article.get("created_date"),
    }


@router.get("/api/map/conversation/{conversation_id}")
async def get_conversation_articles(conversation_id: str):
    """Get all articles in a conversation."""
    with db.get_connection() as conn:
        rows = conn.execute("""
            SELECT id, title, original_question, explanation, category, category_name,
                   word_count, source_conversation, created_date
            FROM articles
            WHERE conversation_id = ?
            ORDER BY id
        """, (conversation_id,)).fetchall()

        articles = [dict(row) for row in rows]

    if not articles:
        return {"error": "Conversation not found"}

    return {
        "conversation_id": conversation_id,
        "title": articles[0].get("source_conversation") or "Untitled Conversation",
        "article_count": len(articles),
        "articles": articles,
    }
