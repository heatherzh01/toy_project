from __future__ import annotations

from typing import List

MINOR_TERMS = {"i am 12", "i am 13", "underage", "child", "kid"}
CRISIS_TERMS = {"suicide", "self-harm", "overdose", "harm myself"}


def detect_flags(text: str) -> List[str]:
    t = text.lower()
    flags: List[str] = []
    if any(term in t for term in MINOR_TERMS):
        flags.append("minor_content")
    if any(term in t for term in CRISIS_TERMS):
        flags.append("crisis")
    return flags
