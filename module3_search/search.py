# module3_search/search.py
"""CLI-callable semantic search over a pre-built FAISS index."""

import argparse
import os
import pickle
import sys
from module3_search.ingest import Chunk
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from dotenv import load_dotenv

load_dotenv()

FAISS_INDEX_PATH: str = os.getenv("FAISS_INDEX_PATH", "module3_search/index.faiss")
EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
DEFAULT_TOP_K: int = int(os.getenv("DEFAULT_TOP_K", "3"))

SNIPPET_LENGTH: int = 300  # characters to show per result


@dataclass
class SearchResult:
    """A single search result with its relevance score.

    Attributes:
        rank: Position in the result list (1-based).
        source: Source filename.
        chunk_index: Index of the chunk within the source document.
        score: L2 distance (lower = more similar).
        text: The matched text chunk.
        snippet: Truncated preview of the text.
    """

    rank: int
    source: str
    chunk_index: int
    score: float
    text: str

    @property
    def snippet(self) -> str:
        """Return a truncated preview of the chunk text."""
        return self.text[:SNIPPET_LENGTH] + ("..." if len(self.text) > SNIPPET_LENGTH else "")


def load_index(index_path: str = FAISS_INDEX_PATH) -> tuple:
    """Load the FAISS index and its metadata from disk.

    Args:
        index_path: Path to the .faiss file.

    Returns:
        Tuple of (faiss.Index, list[Chunk]).

    Raises:
        FileNotFoundError: If the index file does not exist.
    """
    try:
        import faiss
    except ImportError as exc:
        raise ImportError("faiss-cpu is required. Install with: pip install faiss-cpu") from exc

    if not Path(index_path).exists():
        raise FileNotFoundError(
            f"FAISS index not found at '{index_path}'. "
            "Run ingestion first: python -m module3_search.ingest"
        )

    meta_path = index_path.replace(".faiss", "_meta.pkl")
    if not Path(meta_path).exists():
        raise FileNotFoundError(f"Metadata file not found at '{meta_path}'.")

    index = faiss.read_index(index_path)
    with open(meta_path, "rb") as f:
        chunks = pickle.load(f)  # noqa: S301 — trusted internal file

    return index, chunks


def semantic_search(
    query: str,
    top_k: int = DEFAULT_TOP_K,
    index_path: str = FAISS_INDEX_PATH,
    model_name: str = EMBEDDING_MODEL,
) -> list[SearchResult]:
    """Search the FAISS index for the most semantically similar chunks.

    Args:
        query: The natural language search query.
        top_k: Number of top results to return.
        index_path: Path to the persisted FAISS index.
        model_name: Sentence-Transformers model to encode the query.

    Returns:
        Ordered list of ``SearchResult`` objects (most similar first).
    """
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError as exc:
        raise ImportError(
            "sentence-transformers is required. Install with: pip install sentence-transformers"
        ) from exc

    index, chunks = load_index(index_path)

    model = SentenceTransformer(model_name)
    query_vector: np.ndarray = model.encode([query], convert_to_numpy=True).astype(np.float32)

    distances, indices = index.search(query_vector, top_k)

    results: list[SearchResult] = []
    for rank, (dist, idx) in enumerate(zip(distances[0], indices[0]), start=1):
        if idx == -1:
            continue
        chunk = chunks[idx]
        results.append(
            SearchResult(
                rank=rank,
                source=chunk.source,
                chunk_index=chunk.chunk_index,
                score=float(dist),
                text=chunk.text,
            )
        )

    return results


def print_results(results: list[SearchResult], query: str) -> None:
    """Pretty-print search results to stdout."""
    print(f"\n{'='*70}")
    print(f"  Query: \"{query}\"")
    print(f"  Found {len(results)} result(s)")
    print("=" * 70)

    for result in results:
        print(f"\n[#{result.rank}] {result.source}  |  chunk {result.chunk_index}  |  score {result.score:.4f}")
        print("-" * 70)
        print(result.snippet)

    print("\n" + "=" * 70)


def main() -> None:
    """Entry point for the CLI search command."""
    parser = argparse.ArgumentParser(
        description="Semantic search over ingested documents.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Example:\n  python -m module3_search.search \"how decorators work\" --top-k 3",
    )
    parser.add_argument("query", type=str, help="Natural language search query")
    parser.add_argument(
        "--top-k",
        type=int,
        default=DEFAULT_TOP_K,
        dest="top_k",
        help=f"Number of results to return (default: {DEFAULT_TOP_K})",
    )
    parser.add_argument(
        "--index",
        type=str,
        default=FAISS_INDEX_PATH,
        help=f"Path to the FAISS index (default: {FAISS_INDEX_PATH})",
    )

    args = parser.parse_args()

    try:
        results = semantic_search(query=args.query, top_k=args.top_k, index_path=args.index)
        print_results(results, args.query)
    except FileNotFoundError as exc:
        print(f"\n[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:  # noqa: BLE001
        print(f"\n[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
