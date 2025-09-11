from __future__ import annotations

from typing import List
from app.state import GlobalState


async def short_term_memory(state: GlobalState) -> GlobalState:
    # TODO: integrate with convo_index summarize_recent
    last_messages: List[str] = [state.user_msg]
    state.short_ctx = last_messages
    return state
