from __future__ import annotations

import os
import sys
import contextvars
import structlog
import logging

_request_id: contextvars.ContextVar[str] = contextvars.ContextVar("request_id", default="-")


def request_id_context(request_id: str):
    token = _request_id.set(request_id)
    class _Ctx:
        def __enter__(self):
            return None
        def __exit__(self, exc_type, exc, tb):
            _request_id.reset(token)
    return _Ctx()

def _to_level(x):
    if isinstance(x, int): return x
    if isinstance(x, str): return getattr(logging, x.upper(), logging.INFO)
    return logging.INFO

def configure_logging(level: str | int = "INFO") -> None:
    lvl = _to_level(level)

    # 让第三方库（包括 uvicorn、fastapi）都走标准库 logging
    logging.basicConfig(level=lvl, format="%(message)s")

    structlog.configure(
        processors=[
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            # 将我们在 contextvars 中保存的 request_id 合并进事件
            (lambda logger, method_name, event_dict:
                {**event_dict, "request_id": _request_id.get()}),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer(),  # 返回 str（不是 bytes）
        ],
        wrapper_class=structlog.make_filtering_bound_logger(lvl),
        logger_factory=structlog.stdlib.LoggerFactory(),   # ✅ 关键：用 stdlib 工厂
        cache_logger_on_first_use=True,
    )

def get_logger(name: str | None = None):
    return structlog.stdlib.get_logger(name) if name else structlog.stdlib.get_logger()
