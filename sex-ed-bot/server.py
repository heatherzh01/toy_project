from __future__ import annotations

import os
import uuid
import time
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, Request, Depends, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from dotenv import load_dotenv

from app.utils.logging import get_logger, request_id_context, configure_logging
from app.auth.deps import get_current_user_optional

# ⛔️ 注意：不要在顶层 import VectorStore / build_graph（它们会拉起 torch / sentence-transformers）
# from app.memory.vectorstore import VectorStore
# from app.graph import build_graph

load_dotenv()

configure_logging(level="INFO") 

app = FastAPI(title="SexEd Bot", version="0.1.0")

@app.get("/healthz")
def healthz():
    return {"status": "ok"}

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logger = get_logger()

# 延迟初始化的全局对象占位
vector_store = None  # type: ignore
workflow = None      # type: ignore


class HealthResponse(BaseModel):
    status: str


class ChatRequest(BaseModel):
    session_id: str
    user_msg: str
    offline_first: bool = Field(default_factory=lambda: os.getenv("OFFLINE_FIRST", "true").lower() == "true")


class Citation(BaseModel):
    doc_id: str
    title: str
    snippet: str


class ChatResponse(BaseModel):
    answer: str
    citations: List[Citation] = Field(default_factory=list)
    safety_flags: List[str] = Field(default_factory=list)
    model_info: Dict[str, Any] = Field(default_factory=dict)


class IngestRequest(BaseModel):
    paths: List[str]


@app.on_event("startup")
async def _startup() -> None:
    """
    把会触发 heavy 依赖的初始化放到这里（uvicorn 加载 app 后才执行）。
    避免在 import server.py 时就加载 torch / sentence-transformers（与 NumPy ABI 冲突）。
    """
    global vector_store, workflow

    # 这里再做“本地导入”，只在启动时导入这些重依赖的模块
    from app.memory.vectorstore import VectorStore
    from app.graph import build_graph

    try:
        vector_store = VectorStore(persist_directory=os.getenv("CHROMA_DIR", "./.chroma"))
        workflow = build_graph()
        logger.info("startup_completed", chroma_dir=os.getenv("CHROMA_DIR", "./.chroma"))
    except Exception as e:
        # 启动期失败要打日志，后续 /health 能看出来
        logger.error("startup_failed", error=str(e))
        # 不 raise，让 /health 返回非 ok，路由里做保护


@app.middleware("http")
async def add_request_id(request: Request, call_next):
    rid = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    start = time.time()
    with request_id_context(rid):
        response = await call_next(request)
        duration_ms = int((time.time() - start) * 1000)
        logger.info("request_completed", path=str(request.url.path), status_code=response.status_code, duration_ms=duration_ms)
        response.headers["X-Request-ID"] = rid
        return response


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    if vector_store is None or workflow is None:
        return HealthResponse(status="degraded")  # 启动未完全成功
    return HealthResponse(status="ok")


@app.post("/ingest")
async def ingest(
    req: Optional[IngestRequest] = None,
    file: Optional[UploadFile] = File(default=None),
) -> Dict[str, Any]:
    if vector_store is None:
        logger.error("vector_store_not_ready")
        raise HTTPException(status_code=503, detail="Vector store not ready")

    files: List[str] = []
    chunks = 0
    if file is not None:
        tmp_path = f"/tmp/{uuid.uuid4()}_{file.filename}"
        content = await file.read()
        with open(tmp_path, "wb") as f:
            f.write(content)
        added, num = vector_store.ingest_paths([tmp_path])  # type: ignore[attr-defined]
        files.extend(added)
        chunks += num
    if req and req.paths:
        added, num = vector_store.ingest_paths(req.paths)  # type: ignore[attr-defined]
        files.extend(added)
        chunks += num
    return {"ok": True, "files": files, "chunks": chunks}


@app.post("/chat", response_model=ChatResponse)
async def chat(
    req: ChatRequest,
    request: Request,
    user: Optional[Dict[str, Any]] = Depends(get_current_user_optional),
) -> ChatResponse:
    if workflow is None:
        logger.error("workflow_not_ready")
        raise HTTPException(status_code=503, detail="Workflow not ready")

    rid = request.headers.get("X-Request-ID")
    # 避免循环导入：在这里做延迟导入
    from app.state import GlobalState

    state = GlobalState(
        user_id=(user.get("user_id") if user else "anon"),
        session_id=req.session_id,
        turn_id=str(uuid.uuid4()),
        user_msg=req.user_msg,
    )
    logger.info("chat_start", session_id=req.session_id)
    result_state = await workflow.ainvoke(state)  # type: ignore[union-attr]
    logger.info(
        "chat_end",
        session_id=req.session_id,
        model_choice=getattr(result_state, "model_choice", None),
        retrieved_ctx=len(getattr(result_state, "retrieved_ctx", []) or []),
    )
    citations = [
        Citation(
            doc_id=m.get("doc_id", "unknown"),
            title=m.get("title", "unknown"),
            snippet=m.get("snippet", m.get("text", ""))[:240],
        )
        for m in getattr(result_state, "to_persist", {}).get("citations", [])
    ]
    return ChatResponse(
        answer=getattr(result_state, "final_answer", "") or "",
        citations=citations,
        safety_flags=getattr(result_state, "to_persist", {}).get("safety_flags", []),
        model_info={"model": getattr(result_state, "model_choice", None)},
    )


# 放在文件底部，避免提前触发导入副作用
from app.auth.routes import router as auth_router  # noqa: E402
app.include_router(auth_router, prefix="/auth", tags=["auth"])
