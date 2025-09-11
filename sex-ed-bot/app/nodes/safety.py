from __future__ import annotations

from typing import List
from app.state import GlobalState
from app.policies.red_flags import detect_flags


def check_minor(text: str) -> bool:
    return "minor_content" in detect_flags(text)


def check_crisis(text: str) -> bool:
    return "crisis" in detect_flags(text)


def inclusive_language_tips() -> str:
    return (
        "Use inclusive terms like partner(s), people of all genders, and avoid assumptions."
    )


async def safety(state: GlobalState) -> GlobalState:
    flags: List[str] = detect_flags(state.user_msg)
    if flags:
        state.to_persist["safety_flags"] = flags
    if check_minor(state.user_msg) or check_crisis(state.user_msg):
        state.final_answer = (
            "I’m concerned about your safety or age-related topic. Here are local resources and trusted hotlines you can reach out to. If you’re in immediate danger, call local emergency services."
        )
        return state
    return state
