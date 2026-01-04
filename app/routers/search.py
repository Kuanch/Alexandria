"""Search endpoints."""
import time
from typing import Optional, List
from fastapi import APIRouter, Request, Query
from fastapi.responses import HTMLResponse

from ..config import settings
from ..models.search import SearchResponse, SearchResult, GroupedSearchResponse, ConversationResult
from ..services.database import Database
from ..services.keyword_search import KeywordSearchService

router = APIRouter(tags=["search"])
db = Database()
keyword_service = KeywordSearchService(db=db)

# Lazy-loaded semantic service
_semantic_service = None


def get_semantic_service():
    """Lazy-load semantic search service."""
    global _semantic_service
    if _semantic_service is None:
        try:
            from ..services.semantic_search import SemanticSearchService
            _semantic_service = SemanticSearchService()
        except Exception as e:
            print(f"Could not load semantic search: {e}")
    return _semantic_service


@router.get("/search", response_class=HTMLResponse)
async def search_page(
    request: Request,
    q: str = Query("", description="Search query"),
    mode: str = Query("hybrid", description="Search mode: keyword, semantic, hybrid"),
    categories: Optional[str] = Query(None, description="Comma-separated category slugs"),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
):
    """Search page with results."""
    results = []
    total = 0
    took_ms = 0

    if q.strip():
        start_time = time.time()

        category_list = categories.split(",") if categories else None
        offset = (page - 1) * per_page

        if mode == "keyword":
            results = _keyword_search(q, category_list, per_page, offset)
            total = keyword_service.get_count(q, category_list)
        elif mode == "semantic":
            results = _semantic_search(q, category_list, per_page)
            total = len(results)
        else:  # hybrid
            results = _hybrid_search(q, category_list, per_page, offset)
            total = keyword_service.get_count(q, category_list)

        took_ms = (time.time() - start_time) * 1000

    total_pages = (total + per_page - 1) // per_page if total > 0 else 0

    return request.app.state.templates.TemplateResponse(
        "search.html",
        {
            "request": request,
            "query": q,
            "mode": mode,
            "results": results,
            "total": total,
            "took_ms": round(took_ms, 2),
            "page": page,
            "per_page": per_page,
            "total_pages": total_pages,
            "categories": request.app.state.categories,
        }
    )


@router.get("/api/search")
async def search_api(
    q: str = Query(..., min_length=1, description="Search query"),
    mode: str = Query("hybrid", description="Search mode"),
    categories: Optional[str] = Query(None),
    date_from: Optional[str] = Query(None, description="Filter from date (YYYY-MM-DD)"),
    date_to: Optional[str] = Query(None, description="Filter to date (YYYY-MM-DD)"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> SearchResponse:
    """API endpoint for search."""
    start_time = time.time()

    category_list = categories.split(",") if categories else None

    if mode == "keyword":
        results = _keyword_search(q, category_list, limit, offset, date_from, date_to)
        total = keyword_service.get_count(q, category_list, date_from, date_to)
    elif mode == "semantic":
        results = _semantic_search(q, category_list, limit, date_from, date_to)
        total = len(results)
    else:  # hybrid
        results = _hybrid_search(q, category_list, limit, offset, date_from, date_to)
        total = keyword_service.get_count(q, category_list, date_from, date_to)

    took_ms = (time.time() - start_time) * 1000

    return SearchResponse(
        query=q,
        mode=mode,
        total=total,
        results=[SearchResult(**r) for r in results],
        took_ms=round(took_ms, 2),
    )


@router.get("/api/search/grouped")
async def search_grouped_api(
    q: str = Query(..., min_length=1, description="Search query"),
    mode: str = Query("hybrid", description="Search mode"),
    categories: Optional[str] = Query(None),
    date_from: Optional[str] = Query(None, description="Filter from date (YYYY-MM-DD)"),
    date_to: Optional[str] = Query(None, description="Filter to date (YYYY-MM-DD)"),
    limit: int = Query(100, ge=1, le=500, description="Max articles to search"),
) -> GroupedSearchResponse:
    """API endpoint for search with results grouped by conversation."""
    start_time = time.time()

    category_list = categories.split(",") if categories else None

    # Get more results to ensure good conversation coverage
    if mode == "keyword":
        results = _keyword_search(q, category_list, limit, 0, date_from, date_to)
    elif mode == "semantic":
        results = _semantic_search(q, category_list, limit, date_from, date_to)
    else:  # hybrid
        results = _hybrid_search(q, category_list, limit, 0, date_from, date_to)

    # Group by conversation
    conversations = _group_by_conversation(results)

    took_ms = (time.time() - start_time) * 1000

    return GroupedSearchResponse(
        query=q,
        mode=mode,
        total_conversations=len(conversations),
        total_articles=len(results),
        conversations=[ConversationResult(**c) for c in conversations],
        took_ms=round(took_ms, 2),
    )


def _group_by_conversation(results: List[dict]) -> List[dict]:
    """Group search results by conversation."""
    grouped = {}

    for r in results:
        conv_id = r.get("conversation_id") or r["id"]  # Use article ID if no conversation

        if conv_id not in grouped:
            grouped[conv_id] = {
                "conversation_id": conv_id,
                "title": r.get("source_conversation") or r.get("title", "Untitled"),
                "articles": [],
                "best_score": 0,
                "categories": set(),
                "dates": [],
            }

        grouped[conv_id]["articles"].append(r)
        grouped[conv_id]["best_score"] = max(grouped[conv_id]["best_score"], r.get("score", 0))
        grouped[conv_id]["categories"].add(r.get("category", ""))
        if r.get("created_date"):
            grouped[conv_id]["dates"].append(r["created_date"])

    # Format for output
    result = []
    for conv_id, data in grouped.items():
        # Calculate date range
        date_range = None
        if data["dates"]:
            dates = sorted(data["dates"])
            if dates[0] == dates[-1]:
                date_range = dates[0]
            else:
                date_range = f"{dates[0]} to {dates[-1]}"

        result.append({
            "conversation_id": conv_id,
            "title": data["title"],
            "article_count": len(data["articles"]),
            "articles": data["articles"],
            "best_score": data["best_score"],
            "categories": list(data["categories"]),
            "date_range": date_range,
        })

    # Sort by best score descending
    result.sort(key=lambda x: x["best_score"], reverse=True)
    return result


def _keyword_search(
    query: str,
    categories: Optional[List[str]],
    limit: int,
    offset: int,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
) -> List[dict]:
    """Perform keyword search."""
    results = keyword_service.search(query, categories, limit, offset, date_from, date_to)
    return [_format_result(r, "keyword") for r in results]


def _semantic_search(
    query: str,
    categories: Optional[List[str]],
    limit: int,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
) -> List[dict]:
    """Perform semantic search."""
    semantic = get_semantic_service()
    if not semantic:
        return []

    try:
        results = semantic.search(query, limit, categories)
        output = []
        for r in results:
            # Get full article data
            article = db.get_article(r["id"])
            if article:
                # Apply date filtering
                created_date = article.get("created_date")
                if date_from and created_date and created_date < date_from:
                    continue
                if date_to and created_date and created_date > date_to:
                    continue

                article["score"] = r["score"]
                article["snippet"] = _create_snippet(article.get("explanation", ""), query)
                output.append(_format_result(article, "semantic"))
        return output
    except Exception as e:
        print(f"Semantic search error: {e}")
        return []


def _hybrid_search(
    query: str,
    categories: Optional[List[str]],
    limit: int,
    offset: int,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
) -> List[dict]:
    """Perform hybrid search combining keyword and semantic."""
    # Get keyword results (with date filter)
    keyword_results = keyword_service.search(query, categories, limit * 2, 0, date_from, date_to)

    # Get semantic results
    semantic = get_semantic_service()
    semantic_results = []
    if semantic:
        try:
            semantic_results = semantic.search(query, limit * 2, categories)
        except Exception:
            pass

    # Merge results
    scores = {}  # id -> {keyword_score, semantic_score}

    for r in keyword_results:
        scores[r["id"]] = {
            "keyword": r.get("score", 0),
            "semantic": 0,
            "data": r,
        }

    for r in semantic_results:
        # Get full article for date filtering
        article = db.get_article(r["id"])
        if not article:
            continue

        # Apply date filtering for semantic results
        created_date = article.get("created_date")
        if date_from and created_date and created_date < date_from:
            continue
        if date_to and created_date and created_date > date_to:
            continue

        if r["id"] in scores:
            scores[r["id"]]["semantic"] = r.get("score", 0)
        else:
            article["score"] = r["score"]
            article["snippet"] = _create_snippet(article.get("explanation", ""), query)
            scores[r["id"]] = {
                "keyword": 0,
                "semantic": r.get("score", 0),
                "data": article,
            }

    # Calculate combined scores
    results = []
    for article_id, score_data in scores.items():
        combined = (
            score_data["keyword"] * settings.keyword_weight +
            score_data["semantic"] * settings.semantic_weight
        )
        match_type = "both" if score_data["keyword"] > 0 and score_data["semantic"] > 0 else (
            "keyword" if score_data["keyword"] > 0 else "semantic"
        )

        result = _format_result(score_data["data"], match_type)
        result["score"] = combined
        results.append(result)

    # Sort by combined score and apply pagination
    results.sort(key=lambda x: x["score"], reverse=True)
    return results[offset:offset + limit]


def _format_result(article: dict, match_type: str) -> dict:
    """Format an article as a search result."""
    return {
        "id": article["id"],
        "title": article.get("title", ""),
        "category": article.get("category", ""),
        "category_name": article.get("category_name", settings.domain_names.get(article.get("category", ""), "")),
        "snippet": article.get("snippet", ""),
        "score": article.get("score", 0),
        "match_type": match_type,
        "created_date": article.get("created_date"),
        "conversation_id": article.get("conversation_id"),
        "source_conversation": article.get("source_conversation"),
        "original_question": article.get("original_question"),
        "explanation": article.get("explanation"),
    }


def _create_snippet(text: str, query: str, max_length: int = 200) -> str:
    """Create a snippet from text, highlighting query terms."""
    if not text:
        return ""

    # Find a relevant portion of the text
    text_lower = text.lower()
    query_lower = query.lower()

    # Find first occurrence of any query term
    best_pos = 0
    for term in query_lower.split():
        pos = text_lower.find(term)
        if pos != -1:
            best_pos = pos
            break

    # Extract snippet around the match
    start = max(0, best_pos - 50)
    end = min(len(text), best_pos + max_length)

    snippet = text[start:end]
    if start > 0:
        snippet = "..." + snippet
    if end < len(text):
        snippet = snippet + "..."

    return snippet
