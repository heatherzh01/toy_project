from __future__ import annotations

import os
from app.state import GlobalState
from app.models.registry import get_default_model


async def model_router(state: GlobalState) -> GlobalState:
    model = get_default_model()
    state.model_choice = model["name"]
    return state
