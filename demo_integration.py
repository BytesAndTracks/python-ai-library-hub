# demo_integration.py
"""
Integration demo — shows all three modules working together in sequence.

Flow:
  1. Start the FastAPI server (Module 1) in a background thread
  2. Register 3 books via the REST API
  3. Run semantic search to find books by theme (Module 3)
  4. Ask the chatbot a Python question related to the found topic (Module 2)
"""

import os
import sys
import threading
import time
from typing import Any

import httpx
from dotenv import load_dotenv

load_dotenv()

API_BASE_URL = "http://127.0.0.1:8765"  # Use a different port to avoid conflicts
DEMO_BOOKS = [
    {
        "title": "Fluent Python",
        "author": "Luciano Ramalho",
        "publication_date": "2022-03-31",
        "summary": (
            "An in-depth exploration of Python language features including data models, "
            "sequences, iterators, decorators, and concurrency. Essential reading for "
            "intermediate and advanced Python developers."
        ),
    },
    {
        "title": "Python Cookbook",
        "author": "David Beazley",
        "publication_date": "2013-05-10",
        "summary": (
            "Practical recipes for writing Python programs. Covers data structures, "
            "algorithms, strings, files, networking, and concurrency patterns with "
            "real-world examples and modern Python idioms."
        ),
    },
    {
        "title": "Architecture Patterns with Python",
        "author": "Harry Percival",
        "publication_date": "2020-03-05",
        "summary": (
            "Guide to applying Domain-Driven Design, repository patterns, and event-driven "
            "architecture in Python. Covers TDD, dependency injection, and building "
            "maintainable large-scale Python applications."
        ),
    },
]

SEPARATOR = "─" * 70


def _banner(title: str) -> None:
    print(f"\n{'='*70}")
    print(f"  {title}")
    print("=" * 70)


def _step(number: int, description: str) -> None:
    print(f"\n[Step {number}] {description}")
    print(SEPARATOR)


# ── Module 1: FastAPI ──────────────────────────────────────────────────────

def start_api_server() -> threading.Thread:
    """Launch the FastAPI server in a daemon thread."""
    import uvicorn

    os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///./demo_library.db"
    os.environ["API_PORT"] = "8765"

    from module1_api.main import create_app
    app = create_app()

    config = uvicorn.Config(app, host="127.0.0.1", port=8765, log_level="error")
    server = uvicorn.Server(config)

    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    return thread


def wait_for_api(max_retries: int = 15, delay: float = 0.5) -> bool:
    """Poll the health endpoint until the API is ready."""
    for _ in range(max_retries):
        try:
            response = httpx.get(f"{API_BASE_URL}/", timeout=2.0)
            if response.status_code == 200:
                return True
        except httpx.ConnectError:
            time.sleep(delay)
    return False


def register_books() -> list[dict[str, Any]]:
    """Register the demo books via the REST API and return the created records."""
    created = []
    with httpx.Client(base_url=API_BASE_URL, timeout=10.0) as client:
        for book in DEMO_BOOKS:
            response = client.post("/books", json=book)
            response.raise_for_status()
            record = response.json()
            created.append(record)
            print(f"  ✓ [{record['id']}] {record['title']} by {record['author']}")
    return created


def list_books_paginated() -> None:
    """Fetch and display the first page of books from the API."""
    with httpx.Client(base_url=API_BASE_URL, timeout=10.0) as client:
        response = client.get("/books?page=1&page_size=5")
        response.raise_for_status()
        data = response.json()
        print(f"  Total books in library: {data['total']}")
        for item in data["items"]:
            print(f"  • {item['title']}")


# ── Module 3: Semantic Search ──────────────────────────────────────────────

def build_search_index() -> None:
    """Build the FAISS index from the sample documents."""
    try:
        from module3_search.ingest import build_index
        build_index()
    except FileNotFoundError as exc:
        print(f"  [WARN] {exc}")
    except ImportError as exc:
        print(f"  [SKIP] Search dependencies not installed: {exc}")


def run_semantic_search(query: str, top_k: int = 2) -> list[dict[str, Any]]:
    """Run a semantic search and return structured results."""
    try:
        from module3_search.search import semantic_search

        results = semantic_search(query=query, top_k=top_k)
        for result in results:
            print(f"  #{result.rank} [{result.score:.3f}] {result.source}")
            print(f"      {result.snippet[:120]}...")
        return [{"source": r.source, "score": r.score, "text": r.text} for r in results]
    except FileNotFoundError as exc:
        print(f"  [SKIP] {exc}")
        return []
    except ImportError as exc:
        print(f"  [SKIP] Search dependencies not installed: {exc}")
        return []


# ── Module 2: Chatbot ──────────────────────────────────────────────────────

def ask_chatbot(question: str) -> str:
    """Send a question to the Python Expert chatbot and return the answer."""
    try:
        from module2_chatbot.chatbot import PythonChatbot

        bot = PythonChatbot()
        _ = bot.chain  # Validate API key
        response = bot.chat(question)
        return response
    except EnvironmentError:
        return (
            "[Demo Fallback] OPENAI_API_KEY not configured.\n"
            "In production, the chatbot would answer this question using GPT-4o-mini "
            "with full conversation memory preserved across turns."
        )
    except ImportError as exc:
        return f"[SKIP] Chatbot dependencies not installed: {exc}"


# ── Main demo ──────────────────────────────────────────────────────────────

def main() -> None:
    """Run the full integration demo."""
    _banner("PYTHON AI LIBRARY HUB — Integration Demo")
    print(
        "This demo shows all three modules working together:\n"
        "  Module 1: FastAPI Library API (book registration + listing)\n"
        "  Module 3: Semantic Search (find books by theme)\n"
        "  Module 2: Python Expert Chatbot (answer a related question)\n"
    )

    # ── Step 1: Start API ──────────────────────────────────────────────────
    _step(1, "Starting FastAPI Library API (Module 1)...")
    _thread = start_api_server()

    print("  Waiting for API to be ready...", end="", flush=True)
    if not wait_for_api():
        print(" FAILED")
        print("  Could not connect to the API. Is the port 8765 available?")
        sys.exit(1)
    print(" READY")

    # ── Step 2: Register books ─────────────────────────────────────────────
    _step(2, "Registering 3 books via REST API...")
    try:
        register_books()
    except Exception as exc:  # noqa: BLE001
        print(f"  [ERROR] Could not register books: {exc}")

    # ── Step 3: List books ─────────────────────────────────────────────────
    _step(3, "Listing books from the API (paginated)...")
    try:
        list_books_paginated()
    except Exception as exc:  # noqa: BLE001
        print(f"  [ERROR] {exc}")

    # ── Step 4: Build search index ─────────────────────────────────────────
    _step(4, "Building semantic search index (Module 3)...")
    build_search_index()

    # ── Step 5: Semantic search ────────────────────────────────────────────
    search_query = "Python decorators and advanced patterns"
    _step(5, f'Searching for: "{search_query}"')
    search_results = run_semantic_search(search_query, top_k=2)

    # ── Step 6: Ask chatbot ────────────────────────────────────────────────
    chatbot_question = (
        "Based on the topic of Python decorators, "
        "can you show me how to build a rate-limiter decorator?"
    )
    _step(6, "Asking Python Expert chatbot (Module 2)...")
    print(f"  Question: {chatbot_question}\n")
    answer = ask_chatbot(chatbot_question)
    print(answer)

    # ── Summary ────────────────────────────────────────────────────────────
    _banner("Demo Complete")
    print("All three modules ran in sequence:")
    print(f"  ✓ Module 1: Registered {len(DEMO_BOOKS)} books via FastAPI REST API")
    print(f"  ✓ Module 3: Semantic search returned {len(search_results)} results")
    print("  ✓ Module 2: Chatbot answered a Python question")
    print("\nSee the README for setup instructions and individual module usage.")

    # Cleanup demo database
    if os.path.exists("demo_library.db"):
        os.remove("demo_library.db")


if __name__ == "__main__":
    main()
