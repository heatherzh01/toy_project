from __future__ import annotations

from typing import Dict, List, Optional
from pydantic import BaseModel


class GlobalState(BaseModel):
    """Typed global state for LangGraph workflow."""

    user_id: str
    session_id: str
    turn_id: str
    user_msg: str

    model_choice: Optional[str] = None
    short_ctx: List[str] = []
    retrieved_ctx: List[str] = []
    final_answer: Optional[str] = None
    to_persist: Dict[str, object] = {}
