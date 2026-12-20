"""项目内可预期错误的异常体系。"""
from __future__ import annotations


class PaperCheckError(Exception):
    """本项目所有可预期错误的基类。"""


class FileReadError(PaperCheckError):
    """输入文件不可用：不存在、是目录、无权限或不能解码。"""


class AnswerWriteError(PaperCheckError):
    """答案文件无法写入。"""


class EmptyTextError(PaperCheckError):
    """规范化后没有可用于比较的有效字符。"""
