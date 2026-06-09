# module3_search/ingest.py
"""Document ingestion pipeline: load → chunk → embed → index → persist."""

import os
import pickle
from pathlib import Path
from typing import NamedTuple

import numpy as np
from dotenv import load_dotenv

load_dotenv()

DOCS_DIR: str = os.getenv("DOCS_DIR", "module3_search/docs")
FAISS_INDEX_PATH: str = os.getenv("FAISS_INDEX_PATH", "module3_search/index.faiss")
EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "50"))

METADATA_PATH: str = FAISS_INDEX_PATH.replace(".faiss", "_meta.pkl")
SUPPORTED_EXTENSIONS: set[str] = {".txt", ".md"}


class Chunk(NamedTuple):
    """A text chunk with its source metadata."""

    text: str
    source: str  # filename
    chunk_index: int


def load_documents(docs_dir: str = DOCS_DIR) -> list[tuple[str, str]]:
    """Read all .txt and .md files from a directory.

    Args:
        docs_dir: Path to the folder containing documents.

    Returns:
        List of (filename, content) tuples.
    """
    docs_path = Path(docs_dir)
    if not docs_path.exists():
        raise FileNotFoundError(f"Documents directory not found: {docs_dir}")

    documents: list[tuple[str, str]] = []
    for file_path in sorted(docs_path.iterdir()):
        if file_path.suffix.lower() in SUPPORTED_EXTENSIONS:
            content = file_path.read_text(encoding="utf-8")
            documents.append((file_path.name, content))
            print(f"  Loaded: {file_path.name} ({len(content):,} chars)")

    if not documents:
        raise ValueError(f"No .txt or .md files found in {docs_dir}")

    return documents


def chunk_text(text: str, source: str, overlap: int = CHUNK_OVERLAP) -> list[Chunk]:
    """Split text into paragraph-based chunks with optional word overlap.

    Args:
        text: The full document text.
        source: The source filename (for metadata).
        overlap: Number of words to carry over between consecutive chunks.

    Returns:
        List of ``Chunk`` objects.
    """
    # Split on blank lines (paragraph boundaries)
    raw_paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]

    chunks: list[Chunk] = []
    previous_tail: list[str] = []

    for idx, paragraph in enumerate(raw_paragraphs):
        words = paragraph.split()
        combined = previous_tail + words
        chunk_text_content = " ".join(combined)
        chunks.append(Chunk(text=chunk_text_content, source=source, chunk_index=idx))
        previous_tail = words[-overlap:] if overlap > 0 else []

    return chunks


def build_index(
    docs_dir: str = DOCS_DIR,
    index_path: str = FAISS_INDEX_PATH,
    model_name: str = EMBEDDING_MODEL,
    overlap: int = CHUNK_OVERLAP,
) -> int:
    """Run the full ingestion pipeline and persist the FAISS index.

    Args:
        docs_dir: Folder containing source documents.
        index_path: Output path for the .faiss file.
        model_name: Sentence-Transformers model identifier.
        overlap: Word overlap between consecutive chunks.

    Returns:
        Total number of chunks indexed.
    """
    try:
        import faiss
        from sentence_transformers import SentenceTransformer
    except ImportError as exc:
        raise ImportError(
            "Search dependencies missing. Install with: "
            "pip install 'python-ai-library-hub[search]'"
        ) from exc

    print(f"\n[Ingestion] Loading documents from: {docs_dir}")
    documents = load_documents(docs_dir)

    print("[Ingestion] Chunking documents...")
    all_chunks: list[Chunk] = []
    for source, content in documents:
        file_chunks = chunk_text(content, source, overlap)
        all_chunks.extend(file_chunks)
        print(f"  {source}: {len(file_chunks)} chunks")

    print(f"\n[Ingestion] Total chunks: {len(all_chunks)}")
    print(f"[Ingestion] Loading embedding model: {model_name}")
    model = SentenceTransformer(model_name)

    texts = [chunk.text for chunk in all_chunks]
    print("[Ingestion] Generating embeddings...")
    embeddings: np.ndarray = model.encode(texts, show_progress_bar=True, convert_to_numpy=True)

    dimension = embeddings.shape[1]
    print(f"[Ingestion] Building FAISS index (dim={dimension})...")
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings.astype(np.float32))

    # Persist index and metadata side-by-side
    faiss.write_index(index, index_path)
    meta_path = index_path.replace(".faiss", "_meta.pkl")
    with open(meta_path, "wb") as f:
        pickle.dump(all_chunks, f)

    print(f"[Ingestion] Index saved to: {index_path}")
    print(f"[Ingestion] Metadata saved to: {meta_path}")
    return len(all_chunks)


if __name__ == "__main__":
    total = build_index()
    print(f"\nDone. {total} chunks indexed.")
