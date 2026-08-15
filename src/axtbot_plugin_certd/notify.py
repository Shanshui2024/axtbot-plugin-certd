"""
QQ 群消息构造与发送：把 Certd 推送的内容组装成 markdown 消息。
复用 AxTBot 框架的 Sender / Markdown 模型与 MsgSender。
"""
from __future__ import annotations

from app.classes import Markdown, Sender
from app.service.qq_service.MsgSender import send_group_message


def build_markdown(title: str, content: str) -> str:
    """
    组装推送到 QQ 群的 markdown 内容。

    Certd 的 content 本身通常已是 markdown 结构（含换行、链接等），
    这里在其头部追加一个标题，其余原样透传，避免破坏 Certd 的排版。
    """
    title = (title or "").strip()
    content = (content or "").strip()
    if title:
        return f"### 🔔 {title}\n\n{content}" if content else f"### 🔔 {title}"
    return content


async def send_markdown(group_openid: str, content: str) -> dict | None:
    """向指定 QQ 群发送 markdown 消息。"""
    if not group_openid:
        return None
    sender = Sender(msg_type=2, markdown=Markdown(content=content))
    return await send_group_message(group_openid, sender)
