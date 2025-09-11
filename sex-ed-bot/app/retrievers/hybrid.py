from __future__ import annotations

import os
from typing import Any, Dict, List, Tuple
from math import isfinite
from rank_bm25 import BM25Okapi
from app.memory.vectorstore import VectorStore


def _normalize(scores: List[float]) -> List[float]:
    if not scores:
        return scores
    mn = min(scores)
    mx = max(scores)
    if mx - mn < 1e-9:
        return [0.0 for _ in scores]
    return [(s - mn) / (mx - mn) for s in scores]


def hybrid_search(query: str, store: VectorStore, k: int = 4) -> List[Dict[str, Any]]:
    w_vec = float(os.getenv("HYBRID_W_VEC", "0.7"))
    w_bm25 = float(os.getenv("HYBRID_W_BM25", "0.3"))
    vec = store.similarity_search(query, k=k)
    corpus = [v["text"] for v in vec]
    if not corpus:
        return vec
    tokenized = [c.split() for c in corpus]
    bm25 = BM25Okapi(tokenized)
    bm_scores = list(map(float, bm25.get_scores(query.split())))
    bm_scores = [s if isfinite(s) else 0.0 for s in bm_scores]

    # For vector search, approximate scores as inverse of rank
    vec_scores = [1.0 / (i + 1.0) for i in range(len(vec))]

    bm_norm = _normalize(bm_scores)
    vec_norm = _normalize(vec_scores)

    fused: List[Tuple[float, Dict[str, Any]]] = []
    for i, item in enumerate(vec):
        score = w_vec * vec_norm[i] + w_bm25 * bm_norm[i]
        fused.append((score, item))
    fused.sort(key=lambda x: x[0], reverse=True)
    return [it for _, it in fused[:k]]
