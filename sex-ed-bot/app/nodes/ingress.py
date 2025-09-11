from __future__ import annotations

from app.state import GlobalState


async def ingress(state: GlobalState) -> GlobalState:
    return state
