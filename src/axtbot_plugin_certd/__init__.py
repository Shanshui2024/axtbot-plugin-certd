from __future__ import annotations

from app.classes import PluginMetadata
from app.main import app as _app
from app.modules import logger

from .server import router as _certd_router

__meta__ = PluginMetadata(
    name="Certd证书通知",
    version="1.0.0",
    author="Shanshui2024",
    description="接收 Certd 自定义 webhook 推送，把证书通知转发到指定 QQ 群",
    official=False,
)

# 把本插件的 Webhook 路由挂到 AxTBot 自己的 FastAPI 实例上：
# 复用 AxTBot 主 ip:port，回调地址 /notify/certd 与 QQ 回调 /webhook 区分开。
_app.include_router(_certd_router)
logger.info("Certd通知 >>> 已挂载 /notify/certd 路由到 AxTBot FastAPI 实例")
