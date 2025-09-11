from __future__ import annotations

import os
from typing import Optional

try:
    from llama_cpp import Llama  # type: ignore
except Exception:  # pragma: no cover
    Llama = None  # type: ignore


def generate(model_path: str | None, prompt: str, max_tokens: int = 256, temperature: float = 0.2) -> str:
    if model_path is None:
        model_path = os.getenv("MODEL_PATH", "./models/llama-3.2-1b.gguf")
    if Llama is None:
        return "[local LLM unavailable] " + prompt[-200:]
    llm = Llama(model_path=model_path, n_ctx=4096, n_threads=4)
    output = llm(prompt=prompt, max_tokens=max_tokens, temperature=temperature, stop=["</s>"])
    return output["choices"][0]["text"].strip()
