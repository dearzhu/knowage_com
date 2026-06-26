"""应用配置管理"""

import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # Dify Chatflow 配置
    dify_api_key: str = os.getenv("DIFY_API_KEY", "app-RDHR4nKWEiHDo956M91gBkyv")
    dify_knowledge_base_id: str = os.getenv(
        "DIFY_KNOWLEDGE_BASE_ID", "05c00362-daf1-4ad1-9bd4-01902de87039"
    )
    dify_api_base_url: str = os.getenv(
        "DIFY_API_BASE_URL", "https://api.dify.ai/v1"
    )

    # FastAPI 配置
    api_host: str = os.getenv("API_HOST", "0.0.0.0")
    api_port: int = int(os.getenv("API_PORT", "8000"))

    @property
    def chat_endpoint(self) -> str:
        return f"{self.dify_api_base_url}/chat-messages"

    @property
    def workflow_endpoint(self) -> str:
        return f"{self.dify_api_base_url}/workflows/run"


settings = Settings()
