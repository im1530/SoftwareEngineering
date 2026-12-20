"""读取文本文件。"""
from __future__ import annotations

from pathlib import Path

from papercheck.errors import FileReadError


def read_text(path: str) -> str:
    """读取一个文本文件并返回其内容。"""
    target = Path(path)
    if not target.exists():
        raise FileReadError(f"输入文件不存在：{path}")
    if target.is_dir():
        raise FileReadError(f"输入路径是目录而不是文件：{path}")

    try:
        return target.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise FileReadError(f"无法读取输入文件 {path}：{exc}") from exc
