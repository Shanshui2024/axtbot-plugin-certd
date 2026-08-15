"""
插件配置：从框架核心配置中读取 appid / bot_secret 用于 webhook 鉴权，
以及可选的默认通知群 openid。

鉴权所需的 appid / bot_secret 直接复用 AxTBot 框架核心配置
（local.env 中的 FRAMEWORK_APPID / FRAMEWORK_BOT_SECRET），
不额外引入新的密钥项，避免与框架配置漂移。
"""
from __future__ import annotations

from app.modules import config_loader


class Config:
    """插件运行配置。鉴权字段在请求时动态读取，保证配置加载时序正确。"""

    @property
    def appid(self) -> str:
        """框架核心配置中的 appid（用于 webhook 请求头鉴权）"""
        try:
            core = config_loader.get_core_config()
            return str(core.appid).strip()
        except Exception:
            return ""

    @property
    def bot_secret(self) -> str:
        """框架核心配置中的 bot_secret（用于 webhook 请求头鉴权）"""
        try:
            core = config_loader.get_core_config()
            return str(core.bot_secret).strip()
        except Exception:
            return ""

    @property
    def group_openid(self) -> str:
        """兜底通知群 openid：当 Certd 推送的 body 未携带 group_openid 时使用"""
        raw = config_loader.get_raw_data()
        value = raw.get("PLUGIN_CERTD_GROUP_OPENID", "")
        return str(value).strip() if value is not None else ""


config = Config()
