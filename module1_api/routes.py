# module1_api/routes.py
"""APIRouter with all book endpoints."""

import math
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from module1_api.database import get_db
from module1_api.models import Book
from module1_api.schemas import (
    BookCreate,
    BookResponse,
    DEFAULT_PAGE,
    DEFAULT_PAGE_SIZE,
    MAX_PAGE_SIZE,
    PaginatedBooksResponse,
)

router = APIRouter(prefix="/books", tags=["books"])

DbDep = Annotated[AsyncSession, Depends(get_db)]


@router.post(
    "",
    response_model=BookResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new book",
    responses={422: {"description": "Validation error"}},
)
async def create_book(payload: BookCreate, db: DbDep) -> Book:
    """Register a new book in the virtual library.

    Args:
        payload: Book data validated by ``BookCreate``.
        db: Injected async database session.

    Returns:
        The newly created ``Book`` record.
    """
    book = Book(**payload.model_dump())
    db.add(book)
    await db.commit()
    await db.refresh(book)
    return book


@router.get(
    "",
    response_model=PaginatedBooksResponse,
    summary="List all books with pagination",
)
async def list_books(
    db: DbDep,
    page: Annotated[int, Query(ge=1, description="Page number (1-based)")] = DEFAULT_PAGE,
    page_size: Annotated[
        int, Query(ge=1, le=MAX_PAGE_SIZE, description="Items per page")
    ] = DEFAULT_PAGE_SIZE,
) -> PaginatedBooksResponse:
    """Return a paginated list of all books ordered by creation date (newest first).

    Args:
        db: Injected async database session.
        page: Current page number, starting at 1.
        page_size: Number of items per page (max 100).

    Returns:
        A ``PaginatedBooksResponse`` containing items and metadata.
    """
    total_result = await db.execute(select(func.count()).select_from(Book))
    total: int = total_result.scalar_one()

    offset = (page - 1) * page_size
    books_result = await db.execute(
        select(Book).order_by(Book.created_at.desc()).offset(offset).limit(page_size)
    )
    books = list(books_result.scalars().all())

    return PaginatedBooksResponse(
        items=[BookResponse.model_validate(b) for b in books],
        total=total,
        page=page,
        page_size=page_size,
        pages=math.ceil(total / page_size) if total else 1,
    )


@router.get(
    "/search",
    response_model=list[BookResponse],
    summary="Search books by title or author",
)
async def search_books(
    db: DbDep,
    q: Annotated[str, Query(min_length=1, description="Search term for title or author")],
) -> list[Book]:
    """Perform a case-insensitive substring search across title and author fields.

    Args:
        db: Injected async database session.
        q: The search term (matched against both title and author).

    Returns:
        A list of matching ``Book`` records (may be empty).
    """
    pattern = f"%{q}%"
    result = await db.execute(
        select(Book).where(or_(Book.title.ilike(pattern), Book.author.ilike(pattern)))
    )
    return list(result.scalars().all())


@router.get(
    "/{book_id}",
    response_model=BookResponse,
    summary="Get a single book by ID",
    responses={404: {"description": "Book not found"}},
)
async def get_book(book_id: int, db: DbDep) -> Book:
    """Retrieve detailed information about a specific book.

    Args:
        book_id: The primary key of the book.
        db: Injected async database session.

    Returns:
        The requested ``Book`` record.

    Raises:
        HTTPException: 404 if no book with ``book_id`` exists.
    """
    result = await db.execute(select(Book).where(Book.id == book_id))
    book = result.scalar_one_or_none()
    if book is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book with id={book_id} not found.",
        )
    return book
