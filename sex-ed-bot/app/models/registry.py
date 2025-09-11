from __future__ import annotations

import os
from typing import Dict


def get_default_model() -> Dict[str, str | int | bool]:
    path = os.getenv("MODEL_PATH", "./models/llama-3.2-1b.gguf")
    return {
        "name": os.path.basename(path),
        "path": path,
        "ctx_len": 4096,
        "speed_hint": "cpu-small",
        "offline": True,
    }
