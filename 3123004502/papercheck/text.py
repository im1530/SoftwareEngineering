"""文本规范化工具。"""
from __future__ import annotations

import re
import unicodedata

_NON_WORD = re.compile(r"[\W_]+", re.UNICODE)


def normalize_text(text: str) -> str:
    """做 NFKC、小写，并只保留字母、数字和汉字等有效字符。"""
    normalized = unicodedata.normalize("NFKC", text).lower()
    return _NON_WORD.sub("", normalized)
