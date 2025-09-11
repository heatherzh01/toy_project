from __future__ import annotations

from typing import List, Dict, Any
from pydantic import BaseModel
from app.state import GlobalState
from app.models.registry import get_default_model
from app.models.adapters.llama_cpp import generate as llama_generate


class SynthesizedAnswer(BaseModel):
    facts: List[str]
    guidance: str


SYSTEM_STYLE = (
    "You are a supportive, inclusive sex education assistant. Use inclusive language. "
    "Do not provide medical diagnosis. Encourage consulting professionals when needed."
)


async def response(state: GlobalState) -> GlobalState:
    if state.final_answer:
        return state
    model = get_default_model()
    facts: List[str] = state.retrieved_ctx[:5]
    prompt = (
        f"<system>\n{SYSTEM_STYLE}\n</system>\n"
        f"<facts>\n" + "\n".join(f"- {f}" for f in facts) + "\n</facts>\n"
        f"<user>\n{state.user_msg}\n</user>\n"
        "Produce concise, supportive guidance. Do not fabricate facts beyond the provided facts."
    )
    try:
        guidance = llama_generate(model_path=model["path"], prompt=prompt, max_tokens=256, temperature=0.2)
    except Exception:
        guidance = "Based on provided materials, here are key points and best practices."
    out = SynthesizedAnswer(facts=facts, guidance=guidance.strip())
    state.final_answer = out.model_dump_json()
    return state
