"""
Certd Webhook 路由：直接挂载到 AxTBot 的 FastAPI 实例（复用 AxTBot 主 ip:port）。

端点（使用 /notify 前缀，与 QQ 回调 /webhook 区分）：
  POST /notify/certd  接收 Certd「自定义 webhook」推送的证书通知

鉴权：请求头需携带 X-Appid 与 X-Bot-Secret，二者与框架核心配置
（FRAMEWORK_APPID / FRAMEWORK_BOT_SECRET）一致才放行。

消息体模板（严格约束）：
  {
    "appid": "<与框架 appid 一致，可在 Certd 模板里写死>",
    "data": {
      "title": "{title}",
      "content": "{content}",
      "group_openid": "<目标群 openid，可在 Certd 模板里写死>"
    }
  }
"""
from __future__ import annotations

import asyncio
import hmac

from fastapi import APIRouter, Header, Request
from fastapi.responses import JSONResponse

from app.modules import logger

from . import notify
from .config import config

router = APIRouter(prefix="/notify", tags=["CertdNotify"])


# ============================================================
#  鉴权
# ============================================================

def _verify_headers(x_appid: str | None, x_bot_secret: str | None) -> bool:
    """校验请求头中的 appid / bot_secret 是否与框架核心配置一致。"""
    expected_appid = config.appid
    expected_secret = config.bot_secret
    if not expected_appid or not expected_secret:
        logger.warning("Certd通知 >>> 框架核心配置缺少 appid / bot_secret，无法鉴权")
        return False
    if not x_appid or not x_bot_secret:
        return False
    return hmac.compare_digest(x_appid.strip(), expected_appid) and hmac.compare_digest(
        x_bot_secret.strip(), expected_secret
    )


# ============================================================
#  事件处理
# ============================================================

async def _handle_notify(payload: dict) -> None:
    """校验 body 结构并推送 markdown 到目标群。"""
    try:
        appid = str(payload.get("appid") or "").strip()
        data = payload.get("data") or {}
        if not isinstance(data, dict):
            logger.warning("Certd通知 >>> body 中 data 字段缺失或格式错误")
            return

        if appid and appid != config.appid:
            logger.warning(f"Certd通知 >>> body 中 appid 与框架不一致，已忽略")
            return

        title = str(data.get("title") or "").strip()
        content = str(data.get("content") or "").strip()
        group_openid = str(data.get("group_openid") or "").strip() or config.group_openid

        if not content:
            logger.warning("Certd通知 >>> body 缺少有效 content，已忽略")
            return
        if not group_openid:
            logger.warning("Certd通知 >>> 未提供 group_openid（body 或配置均无），已忽略")
            return

        await notify.send_markdown(group_openid, notify.build_markdown(title, content))
        logger.info(f"Certd通知 >>> 已推送证书通知到群 {group_openid}")
    except Exception as e:
        logger.error(f"Certd通知 >>> 处理 webhook 失败: {e}")


def _dispatch(coro) -> None:
    """在运行中的事件循环里调度后台任务，并记录未捕获异常。"""
    task = asyncio.create_task(coro)

    def _done(t: asyncio.Task) -> None:
        try:
            t.result()
        except Exception as e:
            logger.error(f"Certd通知 >>> webhook 后台任务异常: {e}")

    task.add_done_callback(_done)


# ============================================================
#  FastAPI 端点
# ============================================================

@router.post("/certd")
async def certd_webhook(
    request: Request,
    x_appid: str | None = Header(default=None),
    x_bot_secret: str | None = Header(default=None),
):
    if not _verify_headers(x_appid, x_bot_secret):
        return JSONResponse(
            status_code=401, content={"ok": False, "msg": "invalid appid or bot_secret"}
        )
    try:
        payload = await request.json()
    except Exception:
        return JSONResponse(
            status_code=400, content={"ok": False, "msg": "invalid json body"}
        )
    _dispatch(_handle_notify(payload))
    return {"ok": True, "msg": "accepted"}
