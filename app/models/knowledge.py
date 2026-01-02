"""Pydantic models for knowledge items."""
from typing import Optional, List
from pydantic import BaseModel, Field


class KnowledgeItem(BaseModel):
    """A single knowledge article."""

    id: str = Field(..., description="Unique identifier (e.g., 'p1_025')")
    title: str = Field(..., description="Article title")
    original_question: Optional[str] = Field(None, description="The original question asked")
    explanation: str = Field(..., description="The explanation/answer content")
    confidence: Optional[str] = Field(None, description="Confidence level: high/medium/uncertain")
    source_conversation: Optional[str] = Field(None, description="Source conversation title")
    category: str = Field(..., description="Category slug (e.g., '01_programming')")
    category_name: str = Field(..., description="Human-readable category name")
    file_path: Optional[str] = Field(None, description="Path to the markdown file")
    word_count: int = Field(0, description="Word count of the explanation")


class RelatedArticle(BaseModel):
    """A related article reference."""

    id: str
    title: str
    category: str
    category_name: str
    similarity_score: float = Field(..., ge=0.0, le=1.0)
    connection_type: str = Field(..., description="semantic, keyword, or category")


class ArticleDetail(KnowledgeItem):
    """Full article with related articles."""

    related: List[RelatedArticle] = Field(default_factory=list)
    prev_in_category: Optional[str] = Field(None, description="Previous article ID in category")
    next_in_category: Optional[str] = Field(None, description="Next article ID in category")


class CategoryInfo(BaseModel):
    """Information about a category."""

    slug: str = Field(..., description="Category slug (e.g., '01_programming')")
    name: str = Field(..., description="Human-readable name")
    article_count: int = Field(0, description="Number of articles in this category")
    description: Optional[str] = Field(None)
