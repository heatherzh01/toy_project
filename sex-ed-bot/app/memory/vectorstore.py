from __future__ import annotations

import os
from typing import Any, Dict, List, Tuple
import chromadb
from chromadb.utils import embedding_functions

try:
    from pypdf import PdfReader  # type: ignore
except Exception:  # pragma: no cover
    PdfReader = None  # type: ignore


def split_into_chunks(text: str, target_tokens: int = 300, overlap: int = 60) -> List[str]:
    # Approximate tokens as characters/4
    approx_token = max(1, target_tokens * 4)
    approx_overlap = max(1, overlap * 4)
    chunks: List[str] = []
    i = 0
    while i < len(text):
        chunk = text[i : i + approx_token]
        chunks.append(chunk)
        i += max(1, approx_token - approx_overlap)
    return [c.strip() for c in chunks if c.strip()]


def _read_txt(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _read_md(path: str) -> str:
    content = _read_txt(path)
    if content.startswith("---"):
        end = content.find("\n---", 3)
        if end != -1:
            return content[end + 4 :]
    return content


def _read_pdf(path: str) -> str:
    if PdfReader is None:
        return ""
    reader = PdfReader(path)
    texts = []
    for page in reader.pages:
        try:
            texts.append(page.extract_text() or "")
        except Exception:
            continue
    return "\n".join(texts)


class VectorStore:
    def __init__(self, persist_directory: str | None = None) -> None:
        self.persist_directory = persist_directory or os.getenv("CHROMA_DIR", "./.chroma")
        self.client = chromadb.PersistentClient(path=self.persist_directory)
        self.collection = self.client.get_or_create_collection(
            name="sexed", metadata={"hnsw:space": "cosine"}
        )
        # model = os.getenv("EMBEDDING_MODEL", os.getenv("EMBEDDING_MODEL", "bge-small"))
        model = os.getenv("EMBED_MODEL", "BAAI/bge-small-en-v1.5")
        # Fallback to sentence-transformers if not bge
        if "bge" in model:
            self.embedder = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=model)
        else:
            self.embedder = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=model)

    def add_texts(self, docs: List[str], metadatas: List[Dict[str, Any]] | None = None) -> int:
        ids = [f"doc-{self.collection.count() + i}" for i in range(len(docs))]
        self.collection.add(ids=ids, documents=docs, metadatas=metadatas or [{} for _ in docs])
        return len(docs)

    def similarity_search(self, query: str, k: int = 4) -> List[Dict[str, Any]]:
        results = self.collection.query(query_texts=[query], n_results=k)
        out: List[Dict[str, Any]] = []
        for i, doc in enumerate(results.get("documents", [[]])[0]):
            meta = results.get("metadatas", [[]])[0][i] or {}
            out.append({"text": doc, **meta})
        return out

    def ingest_paths(self, paths: List[str]) -> Tuple[List[str], int]:
        files: List[str] = []
        total_chunks = 0
        for p in paths:
            if not os.path.exists(p):
                continue
            text = ""
            if p.lower().endswith(".txt"):
                text = _read_txt(p)
            elif p.lower().endswith(".md"):
                text = _read_md(p)
            elif p.lower().endswith(".pdf"):
                text = _read_pdf(p)
            if not text:
                continue
            chunks = split_into_chunks(text)
            metadatas = [{"source": p, "title": os.path.basename(p), "doc_id": f"{os.path.basename(p)}#{i}"} for i, _ in enumerate(chunks)]
            self.add_texts(chunks, metadatas)
            total_chunks += len(chunks)
            files.append(p)
        return files, total_chunks
