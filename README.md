# 企业知识库检索系统

基于 **Dify Chatflow** 的企业知识库智能检索系统，后端使用 FastAPI，前端使用 Streamlit。

## 项目结构

```
knowage_com/
├── backend/                  # FastAPI 后端
│   ├── __init__.py
│   ├── config.py             # 配置管理（Dify API Key、知识库 ID 等）
│   ├── dify_client.py        # Dify Chatflow API 客户端封装
│   └── main.py               # FastAPI 应用主入口
├── frontend/
│   └── app.py                # Streamlit 对话界面
├── data/                     # 知识库原始 PDF 文件
├── .env                      # 环境变量配置
├── requirements.txt          # Python 依赖
├── start_backend.sh          # 后端启动脚本
└── start_frontend.sh         # 前端启动脚本
```

## 架构设计

```mermaid
graph LR
    User[用户] --> Streamlit[Streamlit 前端 :8501]
    Streamlit --> FastAPI[FastAPI 后端 :8000]
    FastAPI --> Dify[Dify Chatflow API]
    Dify --> KB[企业知识库]
```

## 快速启动

### 1. 启动后端（FastAPI）

```bash
source .venv/bin/activate
uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

或直接运行脚本：

```bash
chmod +x start_backend.sh && ./start_backend.sh
```

验证后端：

```bash
curl http://127.0.0.1:8000/api/health
# {"status":"ok","knowledge_base_id":"05c00362-daf1-4ad1-9bd4-01902de87039"}
```

### 2. 启动前端（Streamlit）

```bash
source .venv/bin/activate
streamlit run frontend/app.py --server.port 8501
```

或直接运行脚本：

```bash
chmod +x start_frontend.sh && ./start_frontend.sh
```

打开浏览器访问 `http://localhost:8501`

## API 文档

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/health` | GET | 健康检查 |
| `/api/chat` | POST | 阻塞模式对话 |
| `/api/chat/stream` | POST | SSE 流式对话 |

### POST /api/chat

**请求体：**
```json
{
    "query": "公司有什么员工福利？",
    "conversation_id": "可选，续传对话时传入",
    "user": "用户标识",
    "inputs": {}
}
```

**响应：**
```json
{
    "answer": "根据员工手册，公司提供五险一金、带薪年假等福利...",
    "conversation_id": "xxx-xxx",
    "message_id": "xxx-xxx"
}
```

## 配置说明

编辑 `.env` 文件：

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `DIFY_API_KEY` | Dify Chatflow API Key | `app-RDHR4nKWEiHDo956M91gBkyv` |
| `DIFY_KNOWLEDGE_BASE_ID` | 知识库 ID | `05c00362-daf1-4ad1-9bd4-01902de87039` |
| `DIFY_API_BASE_URL` | Dify API 地址 | `https://api.dify.ai/v1` |
| `API_PORT` | FastAPI 端口 | `8000` |
| `STREAMLIT_PORT` | Streamlit 端口 | `8501` |
