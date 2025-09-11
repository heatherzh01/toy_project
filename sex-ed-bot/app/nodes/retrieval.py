from __future__ import annotations

from typing import Any, Dict, List
from app.state import GlobalState
from app.memory.vectorstore import VectorStore
from app.retrievers.hybrid import hybrid_search
from app.retrievers.rewrite import rewrite_query

_store: VectorStore | None = None

def _get_store() -> VectorStore:
    global _store
    if _store is None:
        _store = VectorStore()
    return _store


async def retrieval(state: GlobalState) -> GlobalState:
    store = _get_store()
    q = await rewrite_query(state.user_msg)
    results = hybrid_search(query=q, store=store, k=4)
    state.retrieved_ctx = [r["text"] for r in results]
    citations = [{"title": r.get("title", "doc"), "snippet": r.get("text", "")} for r in results]
    state.to_persist["citations"] = citations
    return state
