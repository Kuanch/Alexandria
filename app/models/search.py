"""Pydantic models for search functionality."""
from typing import Optional, List, Literal
from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    """Search request parameters."""

    query: str = Field(..., min_length=1, description="Search query")
    mode: Literal["keyword", "semantic", "hybrid"] = Field(
        "hybrid", description="Search mode"
    )
    categories: Optional[List[str]] = Field(
        None, description="Filter by category slugs"
    )
    limit: int = Field(20, ge=1, le=100, description="Max results to return")
    offset: int = Field(0, ge=0, description="Pagination offset")


class SearchResult(BaseModel):
    """A single search result."""

    id: str
    title: str
    category: str
    category_name: str
    snippet: str = Field(..., description="Highlighted excerpt from content")
    score: float = Field(..., ge=0.0, description="Relevance score")
    match_type: Literal["keyword", "semantic", "both"] = Field(
        ..., description="How this result was matched"
    )
    created_date: Optional[str] = Field(None, description="Article creation date (YYYY-MM-DD)")


class SearchResponse(BaseModel):
    """Search response with results and metadata."""

    query: str
    mode: str
    total: int = Field(..., description="Total matching results")
    results: List[SearchResult]
    took_ms: float = Field(..., description="Search duration in milliseconds")
