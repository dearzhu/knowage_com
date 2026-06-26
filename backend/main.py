"""FastAPI 后端 — 企业知识库检索 Chatflow API"""

from typing import Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from backend.dify_client import dify_client
from backend.config import settings


# ── 请求 / 响应模型 ──────────────────────────────────────────

class ChatRequest(BaseModel):
    query: str
    conversation_id: Optional[str] = None
    user: str = "default-user"
    inputs: Optional[dict] = None


class ChatResponse(BaseModel):
    answer: str
    conversation_id: str
    message_id: str


# ── App 生命周期 ─────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时
    print(f"🚀 企业知识库 Chatflow API 启动")
    print(f"   Dify API: {settings.dify_api_base_url}")
    yield
    # 关闭时
    print("服务关闭")


app = FastAPI(
    title="企业知识库检索 API",
    description="基于 Dify Chatflow 的企业知识库智能检索后端",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS —— 允许 Streamlit 前端跨域访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── API 路由 ─────────────────────────────────────────────────

@app.get("/api/health")
async def health_check():
    """健康检查"""
    return {"status": "ok", "knowledge_base_id": settings.dify_knowledge_base_id}


@app.post("/api/chat", response_model=ChatResponse)
async def chat_blocking(req: ChatRequest):
    """
    阻塞模式：发送查询给 Chatflow，等待完整回答后返回。
    """
    try:
        result = await dify_client.chat(
            query=req.query,
            conversation_id=req.conversation_id,
            user=req.user,
            inputs=req.inputs,
        )
        return ChatResponse(
            answer=result.get("answer", ""),
            conversation_id=result.get("conversation_id", ""),
            message_id=result.get("message_id", ""),
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Chatflow 调用失败: {str(e)}")


@app.post("/api/chat/stream")
async def chat_stream(req: ChatRequest):
    """
    流式模式：通过 SSE 逐块返回 Chatflow 的回答。
    """
    async def event_generator():
        async for chunk in dify_client.chat_stream(
            query=req.query,
            conversation_id=req.conversation_id,
            user=req.user,
            inputs=req.inputs,
        ):
            yield f"data: {chunk}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )
