# Python AI Library Hub

<p align="center">
  <a href="https://www.python.org/downloads/">
    <img src="https://img.shields.io/badge/python-3.11%2B-blue?logo=python&logoColor=white" alt="Python 3.11+">
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/license-MIT-green" alt="MIT License">
  </a>
  <a href="https://github.com/BytesAndTracks/python-ai-library-hub/actions/workflows/ci.yml">
    <img src="https://github.com/BytesAndTracks/python-ai-library-hub/actions/workflows/ci.yml/badge.svg" alt="CI Status">
  </a>
  <img src="https://img.shields.io/badge/coverage-80%25%2B-brightgreen" alt="Coverage">
  <img src="https://img.shields.io/badge/code%20style-ruff-000000?logo=ruff" alt="Ruff">
  <img src="https://img.shields.io/badge/type--checked-mypy-blueviolet" alt="Mypy">
</p>

<p align="center">
  A Python monorepo showcasing three independent yet integrable AI-powered modules:<br>
  a <strong>FastAPI REST library</strong>, a <strong>LangChain chatbot</strong>, and a <strong>semantic document search engine</strong>.
</p>

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                       python-ai-library-hub                          │
│                                                                       │
│  ┌─────────────────┐  ┌──────────────────┐  ┌───────────────────┐   │
│  │   Module 1      │  │   Module 2        │  │   Module 3        │   │
│  │   FastAPI API   │  │   Chatbot         │  │   Semantic Search │   │
│  │                 │  │                   │  │                   │   │
│  │  POST /books    │  │  LangChain +      │  │  sentence-        │   │
│  │  GET  /books    │  │  GPT-4o-mini      │  │  transformers     │   │
│  │  GET  /books/   │  │                   │  │  + FAISS          │   │
│  │       search    │  │  ConversationBuf  │  │                   │   │
│  │  GET  /books/id │  │  ferMemory        │  │  Ingest → Chunk   │   │
│  │                 │  │                   │  │  → Embed → Index  │   │
│  │  SQLAlchemy     │  │  System Prompt:   │  │  → Search         │   │
│  │  SQLite (async) │  │  Python-only      │  │                   │   │
│  │  Pydantic v2    │  │  expert           │  │  FAISS IndexFlat  │   │
│  └────────┬────────┘  └────────┬──────────┘  └────────┬──────────┘  │
│           │                    │                        │             │
│           └────────────────────┴────────────────────────┘             │
│                          demo_integration.py                          │
│              Registers books → Finds by theme → Asks chatbot          │
└─────────────────────────────────────────────────────────────────────┘
```

## Tech Stack

<p>
  <img src="https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white&style=flat-square" height="28">
  <img src="https://img.shields.io/badge/SQLAlchemy-D71F00?logo=sqlalchemy&logoColor=white&style=flat-square" height="28">
  <img src="https://img.shields.io/badge/Pydantic-E92063?logo=pydantic&logoColor=white&style=flat-square" height="28">
  <img src="https://img.shields.io/badge/LangChain-1C3C3C?logo=langchain&logoColor=white&style=flat-square" height="28">
  <img src="https://img.shields.io/badge/OpenAI-412991?logo=openai&logoColor=white&style=flat-square" height="28">
  <img src="https://img.shields.io/badge/FAISS-0467DF?logoColor=white&style=flat-square" height="28">
  <img src="https://img.shields.io/badge/sentence--transformers-FF6F00?style=flat-square" height="28">
  <img src="https://img.shields.io/badge/pytest-0A9EDC?logo=pytest&logoColor=white&style=flat-square" height="28">
  <img src="https://img.shields.io/badge/Ruff-D7FF64?logo=ruff&logoColor=black&style=flat-square" height="28">
</p>

| Module | Stack |
|--------|-------|
| API (Module 1) | FastAPI · SQLAlchemy 2 (async) · SQLite · Pydantic v2 · httpx |
| Chatbot (Module 2) | LangChain · ChatOpenAI · ConversationBufferMemory · Rich |
| Search (Module 3) | sentence-transformers · FAISS · numpy |
| Dev Tooling | pytest · pytest-asyncio · pytest-cov · Ruff · mypy · GitHub Actions |

---

## Quick Start (under 2 minutes)

### 1. Clone and install

```bash
git clone https://github.com/BytesAndTracks/python-ai-library-hub.git
cd python-ai-library-hub
python -m venv .venv && source .venv/bin/activate
pip install -e ".[all]"          # installs all three modules + dev tools
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env and set OPENAI_API_KEY if you want the chatbot to work
```

### 3. Run!

```bash
make run-api          # → http://127.0.0.1:8000/docs  (interactive Swagger UI)
make test             # → pytest with 80%+ coverage
make demo             # → full integration demo (all 3 modules)
```

---

## Module 1 — FastAPI Library API

A production-ready REST API for managing a virtual book library.

> **Screenshot placeholder** — `docs/screenshots/api_swagger.png`

### Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/books` | Register a new book |
| `GET` | `/books` | List all books (paginated) |
| `GET` | `/books/search?q=term` | Search by title or author |
| `GET` | `/books/{id}` | Retrieve a specific book |

### Usage

```bash
make run-api
# Swagger UI: http://127.0.0.1:8000/docs

# Register a book
curl -X POST http://127.0.0.1:8000/books \
  -H "Content-Type: application/json" \
  -d '{"title":"Fluent Python","author":"Luciano Ramalho","publication_date":"2022-03-31","summary":"Deep dive into Python features and idioms."}'

# Search books
curl "http://127.0.0.1:8000/books/search?q=python"

# List with pagination
curl "http://127.0.0.1:8000/books?page=1&page_size=5"
```

### Run tests

```bash
make test
make test-cov    # opens HTML coverage report
```

### Design decisions

- **Async SQLAlchemy** (`aiosqlite` driver) — all DB operations are non-blocking; the API can handle concurrent requests without thread-pool exhaustion.
- **Pydantic v2** — 5–50x faster validation than v1; `from_attributes=True` replaces the deprecated `orm_mode`.
- **`TestClient` → `AsyncClient`** — `httpx.AsyncClient` with `ASGITransport` allows true async test execution with an in-memory SQLite DB, making tests fast and hermetically isolated.

---

## Module 2 — Python Expert Chatbot

A CLI chatbot that answers questions **exclusively about Python**, backed by GPT-4o-mini with conversation memory.

> **Screenshot placeholder** — `docs/screenshots/chatbot_cli.png`

### Usage

```bash
# Interactive mode
make chatbot

# Demo mode (5 pre-defined questions, no interaction required)
make demo-chatbot
```

### Features

- Persistent conversation context via `ConversationBufferMemory`
- Rich terminal UI with markdown rendering
- `/reset` command clears history; `/sair` exits
- Graceful fallback when `OPENAI_API_KEY` is not configured

### Design decisions

- **GPT-4o-mini** — optimal cost/quality tradeoff for a demo: ~$0.15/1M input tokens vs $2.50 for GPT-4o.
- **Lazy chain initialization** — the LangChain chain is built on first use, which means the CLI starts instantly even without dependencies installed (it fails gracefully at the first `chat()` call).
- **System prompt scoping** — injecting a strict "Python-only" system prompt is more reliable than runtime output filtering; it leverages the model's instruction following rather than post-processing.

---

## Module 3 — Semantic Search Engine

A local, API-cost-free semantic search engine using `sentence-transformers` and FAISS.

> **Screenshot placeholder** — `docs/screenshots/semantic_search.png`

### Pipeline

```
docs/*.md  →  load  →  chunk (paragraph + overlap)  →  embed  →  FAISS index  →  search
```

### Usage

```bash
# Step 1: Build the index from sample docs
make ingest

# Step 2: Search
make search QUERY="how Python handles concurrency"
make search QUERY="list vs tuple when to use"
make search-top5 QUERY="async await event loop"

# Or directly via Python
python -m module3_search.search "decorator pattern examples" --top-k 3
```

### Design decisions

- **`all-MiniLM-L6-v2`** — 22M parameter model; runs on CPU in <100ms per query. Zero API cost. 384-dim embeddings fit 1M vectors in ~1.5GB RAM.
- **`IndexFlatL2`** — exact L2 nearest-neighbor search; appropriate for <100k vectors. For larger corpora, swap to `IndexIVFFlat` with `nprobe` tuning.
- **Paragraph-based chunking with overlap** — preserves semantic coherence better than fixed-size character splits; overlap prevents losing context at chunk boundaries.

---

## Integration Demo

Runs all three modules in sequence:

```bash
make demo
```

Flow:
1. Starts the FastAPI server in a background thread
2. Registers 3 books via REST API
3. Builds the semantic search index from sample docs
4. Searches for books by theme using FAISS
5. Asks the chatbot a question related to the search topic

---

## Project Structure

```
python-ai-library-hub/
├── module1_api/
│   ├── __init__.py
│   ├── database.py      # Engine, session factory, Base
│   ├── models.py        # SQLAlchemy ORM models
│   ├── schemas.py       # Pydantic v2 request/response schemas
│   ├── routes.py        # APIRouter with all endpoints
│   ├── main.py          # App factory + lifespan + entry point
│   └── tests/
│       ├── __init__.py
│       └── test_api.py  # 12 async integration tests
├── module2_chatbot/
│   ├── __init__.py
│   ├── chatbot.py       # PythonChatbot class + LangChain chain
│   ├── cli.py           # Interactive CLI with Rich
│   └── demo_questions.py
├── module3_search/
│   ├── __init__.py
│   ├── ingest.py        # Load → chunk → embed → index
│   ├── search.py        # Query → embed → FAISS search → results
│   └── docs/
│       ├── 01_python_basics.md
│       ├── 02_python_oop.md
│       ├── 03_python_async.md
│       ├── 04_python_decorators.md
│       └── 05_python_data_structures.md
├── demo_integration.py
├── Makefile
├── pyproject.toml
├── .env.example
├── .gitignore
└── .github/
    └── workflows/
        └── ci.yml
```

---

## Development

```bash
make lint          # Ruff linter
make format        # Ruff formatter
make lint-fix      # Auto-fix lint issues
make typecheck     # mypy strict mode
make clean         # Remove generated files (DB, index, cache)
```

---

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feat/my-feature`
3. Run tests: `make test`
4. Run linter: `make lint`
5. Open a pull request

---

## License

MIT License — see [LICENSE](LICENSE) for details.

---

<p align="center">
  Built with Python 3.11+ · FastAPI · LangChain · sentence-transformers · FAISS
</p>
