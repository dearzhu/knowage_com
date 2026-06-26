"""Streamlit 前端 — 企业知识库检索对话界面"""

import json
import httpx
import streamlit as st

# ── 页面配置 ─────────────────────────────────────────────────

st.set_page_config(
    page_title="企业知识库 · 智能检索",
    page_icon="📚",
    layout="wide",
)

# ── 常量 ─────────────────────────────────────────────────────

import os
API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")
API_CHAT = f"{API_BASE}/api/chat"
API_HEALTH = f"{API_BASE}/api/health"

# ── 会话状态初始化 ───────────────────────────────────────────

if "messages" not in st.session_state:
    st.session_state.messages = []

if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = None

if "backend_ok" not in st.session_state:
    st.session_state.backend_ok = False


# ── 后端健康检查 ─────────────────────────────────────────────

def check_backend():
    try:
        r = httpx.get(API_HEALTH, timeout=5)
        if r.status_code == 200:
            data = r.json()
            st.session_state.backend_ok = True
            return data
    except Exception:
        st.session_state.backend_ok = False
    return None


# ── 发送消息（阻塞模式） ─────────────────────────────────────

def send_message(query: str):
    payload = {
        "query": query,
        "conversation_id": st.session_state.conversation_id or "",
        "user": "streamlit-user",
    }
    try:
        with httpx.Client(timeout=120.0) as client:
            resp = client.post(API_CHAT, json=payload)
            resp.raise_for_status()
            data = resp.json()
        st.session_state.conversation_id = data["conversation_id"]
        return data["answer"]
    except Exception as e:
        return f"❌ 请求失败: {str(e)}"


# ── 侧边栏 ───────────────────────────────────────────────────

with st.sidebar:
    st.title("📚 企业知识库")
    st.markdown("---")

    # 后端状态
    health = check_backend()
    if health:
        st.success(f"✅ 后端已连接\n知识库: `{health['knowledge_base_id'][:8]}...`")
    else:
        st.error("❌ 后端未连接\n请确保 FastAPI 已启动")

    st.markdown("---")
    st.caption("知识库 ID")
    st.code("05c00362-daf1-4ad1-9bd4-01902de87039", language="text")

    st.markdown("---")

    # 新建对话
    if st.button("🗑️ 新建对话", use_container_width=True):
        st.session_state.messages = []
        st.session_state.conversation_id = None
        st.rerun()

    st.markdown("---")
    st.caption("Powered by Dify Chatflow")


# ── 主聊天界面 ───────────────────────────────────────────────

st.title("💬 企业知识库智能检索")

st.markdown(
    "向企业知识库提问，AI 将基于已上传的文档（员工手册、政策文件等）为你解答。"
)

# 显示聊天历史
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 聊天输入
if prompt := st.chat_input("请输入你的问题..."):
    # 显示用户消息
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 请求 AI 回答（带加载状态）
    with st.chat_message("assistant"):
        with st.spinner("正在检索知识库..."):
            answer = send_message(prompt)
        st.markdown(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})
