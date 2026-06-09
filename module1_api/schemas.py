# module1_api/schemas.py
"""Pydantic v2 schemas for request validation and response serialization."""

from datetime import date, datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator

TITLE_MIN_LENGTH = 1
AUTHOR_MIN_LENGTH = 2
SUMMARY_MIN_LENGTH = 10
DEFAULT_PAGE = 1
DEFAULT_PAGE_SIZE = 10
MAX_PAGE_SIZE = 100


class BookCreate(BaseModel):
    """Payload required to register a new book."""

    title: Annotated[str, Field(min_length=TITLE_MIN_LENGTH, max_length=255, examples=["Fluent Python"])]
    author: Annotated[str, Field(min_length=AUTHOR_MIN_LENGTH, max_length=255, examples=["Luciano Ramalho"])]
    publication_date: Annotated[date, Field(examples=["2022-03-31"])]
    summary: Annotated[str, Field(min_length=SUMMARY_MIN_LENGTH, examples=["An in-depth exploration of Python features."])]

    @field_validator("title", "author", mode="before")
    @classmethod
    def strip_whitespace(cls, value: str) -> str:
        """Remove leading/trailing whitespace from string fields."""
        return value.strip()

    @field_validator("publication_date", mode="before")
    @classmethod
    def validate_not_future(cls, value: date) -> date:
        """Reject publication dates set in the future."""
        if isinstance(value, str):
            value = date.fromisoformat(value)
        if value > date.today():
            raise ValueError("publication_date cannot be in the future")
        return value


class BookResponse(BaseModel):
    """Full book representation returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author: str
    publication_date: date
    summary: str
    created_at: datetime


class PaginatedBooksResponse(BaseModel):
    """Paginated list of books with metadata."""

    items: list[BookResponse]
    total: int
    page: int
    page_size: int
    pages: int


class ErrorResponse(BaseModel):
    """Standardized error envelope."""

    detail: str
