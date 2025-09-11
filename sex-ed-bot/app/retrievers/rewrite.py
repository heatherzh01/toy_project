from __future__ import annotations

import asyncio
from app.models.registry import get_default_model
from app.models.adapters.llama_cpp import generate as llama_generate


async def rewrite_query(q: str) -> str:
    try:
        prompt = (
            "You rewrite user queries for retrieval. Keep key terms, remove fluff, expand synonyms.\n"
            f"Original: {q}\nRewritten:"
        )
        out = llama_generate(None, prompt, max_tokens=48, temperature=0.0)
        out = out.strip().split("\n")[0]
        return out or q
    except Exception:
        await asyncio.sleep(0)
        return q
