"""Chunk local docs and load them into a persistent Chroma collection.

No embedding provider is configured on purpose: chromadb's bundled default
embedding function (a local ONNX MiniLM model) is good enough for a first
support bot and needs no API key. Swap it for something better the day it
isn't good enough, and log that day in FRICTION.md.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import chromadb

COLLECTION_NAME = "spidey_docs"
CHUNK_SIZE = 1200
CHUNK_OVERLAP = 150
DOC_GLOBS = ("*.md", "*.mdx", "*.txt")


@dataclass(frozen=True)
class Chunk:
    id: str
    text: str
    source: str


def load_chunks(docs_path: str) -> list[Chunk]:
    root = Path(docs_path)
    if not root.exists():
        raise RuntimeError(f"docs path does not exist: {docs_path}")

    chunks: list[Chunk] = []
    files: list[Path] = []
    for pattern in DOC_GLOBS:
        files.extend(root.rglob(pattern))

    for file_path in sorted(files):
        text = file_path.read_text(encoding="utf-8", errors="ignore")
        rel = str(file_path.relative_to(root))
        for i, piece in enumerate(_split(text)):
            chunks.append(Chunk(id=f"{rel}::{i}", text=piece, source=rel))

    return chunks


def _split(text: str) -> list[str]:
    if len(text) <= CHUNK_SIZE:
        return [text] if text.strip() else []

    pieces: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))
        pieces.append(text[start:end])
        if end == len(text):
            break
        start = end - CHUNK_OVERLAP
    return [p for p in pieces if p.strip()]


def build_index(docs_path: str, persist_dir: str) -> int:
    chunks = load_chunks(docs_path)
    if not chunks:
        raise RuntimeError(f"no documents found under {docs_path}")

    client = chromadb.PersistentClient(path=persist_dir)
    client.delete_collection(COLLECTION_NAME) if COLLECTION_NAME in [
        c.name for c in client.list_collections()
    ] else None
    collection = client.get_or_create_collection(COLLECTION_NAME)

    collection.add(
        ids=[c.id for c in chunks],
        documents=[c.text for c in chunks],
        metadatas=[{"source": c.source} for c in chunks],
    )
    return len(chunks)


def get_collection(persist_dir: str):
    client = chromadb.PersistentClient(path=persist_dir)
    return client.get_collection(COLLECTION_NAME)
