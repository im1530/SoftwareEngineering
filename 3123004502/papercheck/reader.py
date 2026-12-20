"""读取文本文件，并处理常见编码与网页 HTML 噪声。"""
from __future__ import annotations

import codecs
import html
import re
import unicodedata
from html.parser import HTMLParser
from pathlib import Path

from papercheck.errors import FileReadError

_FALLBACK_ENCODINGS = ("utf-8", "gb18030", "utf-16")
_BLOB_CELL = re.compile(
    r'<td\b[^>]*\bclass="[^"]*blob-code[^"]*"[^>]*>(.*?)</td>',
    re.IGNORECASE | re.DOTALL,
)
_TAG = re.compile(r"<[^>]+>", re.DOTALL)
_SCRIPT_OR_STYLE = re.compile(
    r"<(script|style)\b[^>]*>.*?</\1\s*>", re.IGNORECASE | re.DOTALL
)
_HTML_HINT = re.compile(r"<!doctype\s+html|<html\b", re.IGNORECASE)
_CJK = re.compile(r"[\u4e00-\u9fff]")
_ASCII_LETTER = re.compile(r"[A-Za-z]")


class _HTMLTextParser(HTMLParser):
    """收集 HTML 中不属于 script/style 的文本。"""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._skip_depth = 0
        self._parts: list[str] = []

    def handle_starttag(self, tag: str, _attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() in ("script", "style"):
            self._skip_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in ("script", "style") and self._skip_depth:
            self._skip_depth -= 1

    def handle_data(self, data: str) -> None:
        if not self._skip_depth:
            self._parts.append(data)

    def text(self) -> str:
        """返回解析器收集到的全部文本。"""
        return "".join(self._parts)


def _decode_bytes(raw: bytes, path: str) -> str:
    """按常见编码依次尝试解码文件字节。"""
    if raw.startswith(codecs.BOM_UTF16_LE) or raw.startswith(codecs.BOM_UTF16_BE):
        try:
            return raw.decode("utf-16")
        except UnicodeDecodeError:
            pass

    for encoding in _FALLBACK_ENCODINGS:
        try:
            return raw.decode(encoding)
        except (UnicodeDecodeError, LookupError):
            continue
    raise FileReadError(f"无法识别的文件编码（已尝试 UTF-8/GB18030/UTF-16）：{path}")


def _looks_like_html(text: str) -> bool:
    """根据文件开头判断是否为 HTML 文档。"""
    return bool(_HTML_HINT.search(text[:4096]))


def _extract_blob_cells(html_text: str) -> str:
    """优先从 GitHub 代码页的 blob-code 单元格中提取正文。"""
    cells = _BLOB_CELL.findall(html_text)
    if not cells:
        return ""

    parts: list[str] = []
    for cell in cells:
        cell = _SCRIPT_OR_STYLE.sub("", cell)
        parts.append(html.unescape(_TAG.sub("", cell)))
    return "\n".join(parts)


def _strip_html(html_text: str) -> str:
    """把 HTML 转成纯文本，并在中文页面中减少英文导航噪声。"""
    parser = _HTMLTextParser()
    parser.feed(html_text)
    parser.close()
    text = parser.text()

    cjk_count = len(_CJK.findall(text))
    ascii_count = len(_ASCII_LETTER.findall(text))
    if cjk_count and cjk_count >= ascii_count:
        text = _ASCII_LETTER.sub("", text)
    return text.strip()


def read_text(path: str) -> str:
    """读取文件；自动兼容编码，并对 HTML 页面做正文提取。"""
    target = Path(path)
    if not target.exists():
        raise FileReadError(f"输入文件不存在：{path}")
    if target.is_dir():
        raise FileReadError(f"输入路径是目录而不是文件：{path}")

    try:
        raw = target.read_bytes()
    except OSError as exc:
        raise FileReadError(f"无法读取输入文件 {path}：{exc}") from exc

    text = _decode_bytes(raw, path)
    text = text.replace("\ufeff", "").replace("\x00", "")
    text = unicodedata.normalize("NFKC", text)

    if _looks_like_html(text):
        blob_text = _extract_blob_cells(text)
        text = blob_text if blob_text.strip() else _strip_html(text)
    return text
