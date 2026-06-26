"""Dify Chatflow API 客户端封装"""

from typing import Optional, AsyncGenerator
import json
import httpx
from backend.config import settings


class DifyClient:
    """Dify Chatflow API 客户端"""

    def __init__(self):
        self.api_key = settings.dify_api_key
        self.base_url = settings.dify_api_base_url
        self.chat_endpoint = settings.chat_endpoint
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    async def chat(
        self,
        query: str,
        conversation_id: Optional[str] = None,
        user: str = "default-user",
        inputs: Optional[dict] = None,
        response_mode: str = "blocking",
    ) -> dict:
        """
        发送消息到 Dify Chatflow

        Args:
            query: 用户查询内容
            conversation_id: 对话ID（续传对话时使用）
            user: 用户标识
            inputs: 额外的输入变量
            response_mode: 响应模式（blocking/streaming）

        Returns:
            Dify API 响应字典
        """
        payload = {
            "inputs": inputs or {},
            "query": query,
            "response_mode": response_mode,
            "conversation_id": conversation_id or "",
            "user": user,
        }

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                self.chat_endpoint,
                headers=self.headers,
                json=payload,
            )
            response.raise_for_status()
            return response.json()

    async def chat_stream(
        self,
        query: str,
        conversation_id: Optional[str] = None,
        user: str = "default-user",
        inputs: Optional[dict] = None,
    ) -> AsyncGenerator[str, None]:
        """
        流式发送消息到 Dify Chatflow

        返回异步生成器，逐块产出 SSE 事件
        """
        payload = {
            "inputs": inputs or {},
            "query": query,
            "response_mode": "streaming",
            "conversation_id": conversation_id or "",
            "user": user,
        }

        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream(
                "POST", self.chat_endpoint, headers=self.headers, json=payload
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        yield line[6:] + "\n"


# 创建全局实例
dify_client = DifyClient()
