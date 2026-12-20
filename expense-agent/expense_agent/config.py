"""从 .env 读取 DeepSeek 配置。"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

from expense_agent.errors import AgentConfigError

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ENV_FILE = PROJECT_ROOT / ".env"


@dataclass(frozen=True)
class Settings:
    """运行 Agent 所需的模型配置。"""

    api_key: str
    base_url: str
    model: str
    timeout_seconds: float


def load_settings(
    *,
    require_key: bool = True,
    env_file: str | Path | None = None,
) -> Settings:
    """加载本机 .env，并检查 API Key 是否存在。"""
    load_dotenv(dotenv_path=Path(env_file) if env_file else DEFAULT_ENV_FILE, override=False)
    api_key = (os.getenv("DEEPSEEK_API_KEY") or "").strip()
    if require_key and not api_key:
        raise AgentConfigError(
            "未配置 DEEPSEEK_API_KEY。请复制 expense-agent/.env.example 为 "
            "expense-agent/.env，并填入自己的 DeepSeek API Key。"
        )

    try:
        timeout = float(os.getenv("AGENT_TIMEOUT_SECONDS", "30"))
    except ValueError as exc:
        raise AgentConfigError("AGENT_TIMEOUT_SECONDS 必须是数字") from exc

    return Settings(
        api_key=api_key,
        base_url=(os.getenv("DEEPSEEK_BASE_URL") or "https://api.deepseek.com").strip(),
        model=(os.getenv("DEEPSEEK_MODEL") or "deepseek-chat").strip(),
        timeout_seconds=timeout,
    )
