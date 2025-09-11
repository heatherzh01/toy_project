from __future__ import annotations

from app.state import GlobalState


async def egress(state: GlobalState) -> GlobalState:
    # TODO: persist analytics, memory updates
    return state
