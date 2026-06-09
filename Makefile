# Makefile — python-ai-library-hub
# Usage: make <target>

.PHONY: help install install-all run-api test test-cov lint format \
        ingest demo search clean

PYTHON     := python3
PIP        := $(PYTHON) -m pip
UVICORN    := $(PYTHON) -m uvicorn
PYTEST     := $(PYTHON) -m pytest
RUFF       := $(PYTHON) -m ruff

# ── Default target ─────────────────────────────────────────────────────────
help: ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
		| awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# ── Installation ───────────────────────────────────────────────────────────
install: ## Install Module 1 (API) dependencies
	$(PIP) install -e ".[api,dev]"

install-chatbot: ## Install Module 2 (Chatbot) dependencies
	$(PIP) install -e ".[chatbot]"

install-search: ## Install Module 3 (Search) dependencies
	$(PIP) install -e ".[search]"

install-all: ## Install all dependencies (API + Chatbot + Search + Dev)
	$(PIP) install -e ".[all]"
	@cp -n .env.example .env 2>/dev/null && echo ".env created from .env.example" || echo ".env already exists"

# ── Module 1: API ──────────────────────────────────────────────────────────
run-api: ## Start the FastAPI Library API (hot-reload enabled)
	$(UVICORN) module1_api.main:app --host 127.0.0.1 --port 8000 --reload

# ── Testing ────────────────────────────────────────────────────────────────
test: ## Run pytest with coverage (Module 1)
	$(PYTEST)

test-cov: ## Run pytest and open HTML coverage report
	$(PYTEST) --cov-report=html
	open htmlcov/index.html 2>/dev/null || xdg-open htmlcov/index.html 2>/dev/null || true

test-verbose: ## Run pytest with verbose output
	$(PYTEST) -v

# ── Code Quality ───────────────────────────────────────────────────────────
lint: ## Run Ruff linter
	$(RUFF) check .

format: ## Format code with Ruff
	$(RUFF) format .

lint-fix: ## Auto-fix lint issues with Ruff
	$(RUFF) check --fix .

typecheck: ## Run mypy type checker
	$(PYTHON) -m mypy module1_api module2_chatbot module3_search

# ── Module 2: Chatbot ──────────────────────────────────────────────────────
chatbot: ## Start the interactive Python Expert chatbot CLI
	$(PYTHON) -m module2_chatbot.cli

demo-chatbot: ## Run chatbot with 5 pre-defined demo questions
	$(PYTHON) module2_chatbot/demo_questions.py

# ── Module 3: Search ───────────────────────────────────────────────────────
ingest: ## Ingest documents and build the FAISS semantic search index
	$(PYTHON) -m module3_search.ingest

search: ## Search the index (usage: make search QUERY="python decorators")
ifndef QUERY
	@echo "Usage: make search QUERY=\"your search query\""
	@exit 1
endif
	$(PYTHON) -m module3_search.search "$(QUERY)" --top-k 3

search-top5: ## Search with top 5 results (usage: make search-top5 QUERY="async python")
ifndef QUERY
	@echo "Usage: make search-top5 QUERY=\"your search query\""
	@exit 1
endif
	$(PYTHON) -m module3_search.search "$(QUERY)" --top-k 5

# ── Integration Demo ───────────────────────────────────────────────────────
demo: ## Run the full integration demo (all 3 modules)
	$(PYTHON) demo_integration.py

# ── Cleanup ────────────────────────────────────────────────────────────────
clean: ## Remove generated files (DB, index, coverage, cache)
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete 2>/dev/null || true
	rm -f library.db demo_library.db
	rm -f module3_search/index.faiss module3_search/index_meta.pkl
	rm -rf htmlcov .coverage .pytest_cache .mypy_cache .ruff_cache
	@echo "Cleaned up generated files."
