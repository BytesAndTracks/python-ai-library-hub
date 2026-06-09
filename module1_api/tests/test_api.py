# module1_api/tests/test_api.py
"""Integration tests for the Virtual Library API using an in-memory SQLite database."""

import os
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

# Use an isolated in-memory database for each test session.
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///:memory:"

from module1_api.database import Base, get_db  # noqa: E402
from module1_api.main import create_app  # noqa: E402

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

test_engine = create_async_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestSessionLocal = async_sessionmaker(bind=test_engine, class_=AsyncSession, expire_on_commit=False)


async def override_get_db():
    async with TestSessionLocal() as session:
        yield session


@pytest_asyncio.fixture(scope="function", autouse=True)
async def setup_database():
    """Create tables before each test and drop them after."""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def client():
    """Return an AsyncClient wired to the test app with DB override."""
    app = create_app()
    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


VALID_BOOK = {
    "title": "Fluent Python",
    "author": "Luciano Ramalho",
    "publication_date": "2022-03-31",
    "summary": "An in-depth exploration of Python language features and idioms.",
}


# ── POST /books ────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_create_book_success(client: AsyncClient) -> None:
    """Creating a valid book returns 201 with the persisted resource."""
    response = await client.post("/books", json=VALID_BOOK)
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == VALID_BOOK["title"]
    assert data["author"] == VALID_BOOK["author"]
    assert "created_at" in data


@pytest.mark.asyncio
async def test_create_book_missing_title_returns_422(client: AsyncClient) -> None:
    """Omitting a required field must return 422 Unprocessable Entity."""
    payload = {k: v for k, v in VALID_BOOK.items() if k != "title"}
    response = await client.post("/books", json=payload)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_book_short_summary_returns_422(client: AsyncClient) -> None:
    """A summary shorter than the minimum length must be rejected."""
    payload = {**VALID_BOOK, "summary": "Short"}
    response = await client.post("/books", json=payload)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_book_future_date_returns_422(client: AsyncClient) -> None:
    """A publication date in the future must be rejected by the validator."""
    payload = {**VALID_BOOK, "publication_date": "2099-01-01"}
    response = await client.post("/books", json=payload)
    assert response.status_code == 422


# ── GET /books ─────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_list_books_empty(client: AsyncClient) -> None:
    """Listing books on an empty database returns an empty items list."""
    response = await client.get("/books")
    assert response.status_code == 200
    data = response.json()
    assert data["items"] == []
    assert data["total"] == 0


@pytest.mark.asyncio
async def test_list_books_pagination(client: AsyncClient) -> None:
    """Pagination metadata must reflect the actual number of records."""
    for i in range(5):
        await client.post("/books", json={**VALID_BOOK, "title": f"Book {i}"})

    response = await client.get("/books?page=1&page_size=2")
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 2
    assert data["total"] == 5
    assert data["pages"] == 3


# ── GET /books/search ──────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_search_books_by_title(client: AsyncClient) -> None:
    """Search by title substring must return matching records."""
    await client.post("/books", json=VALID_BOOK)
    response = await client.get("/books/search?q=Fluent")
    assert response.status_code == 200
    results = response.json()
    assert len(results) == 1
    assert results[0]["title"] == "Fluent Python"


@pytest.mark.asyncio
async def test_search_books_by_author(client: AsyncClient) -> None:
    """Search by author substring must return matching records."""
    await client.post("/books", json=VALID_BOOK)
    response = await client.get("/books/search?q=Ramalho")
    assert response.status_code == 200
    results = response.json()
    assert len(results) == 1


@pytest.mark.asyncio
async def test_search_books_no_results(client: AsyncClient) -> None:
    """Searching for a non-existent term must return an empty list (not 404)."""
    await client.post("/books", json=VALID_BOOK)
    response = await client.get("/books/search?q=ZZZnonexistent")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_search_books_case_insensitive(client: AsyncClient) -> None:
    """Search must be case-insensitive."""
    await client.post("/books", json=VALID_BOOK)
    response = await client.get("/books/search?q=fluent")
    assert response.status_code == 200
    assert len(response.json()) == 1


# ── GET /books/{id} ────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_get_book_success(client: AsyncClient) -> None:
    """Fetching an existing book by its ID returns the full record."""
    create_resp = await client.post("/books", json=VALID_BOOK)
    book_id = create_resp.json()["id"]

    response = await client.get(f"/books/{book_id}")
    assert response.status_code == 200
    assert response.json()["id"] == book_id


@pytest.mark.asyncio
async def test_get_book_not_found(client: AsyncClient) -> None:
    """Requesting a non-existent book ID must return 404."""
    response = await client.get("/books/99999")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


# ── Health check ───────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_health_check(client: AsyncClient) -> None:
    """Root endpoint must return 200 with status ok."""
    response = await client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
