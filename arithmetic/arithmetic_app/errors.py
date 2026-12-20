"""项目内可预期错误的异常体系。"""
from __future__ import annotations


class ArithmeticAppError(Exception):
    """本项目所有可预期错误的基类。"""


class GenerationError(ArithmeticAppError):
    """题目生成失败，例如范围太小、无法产生足够多的不重复题目。"""


class ParseError(ArithmeticAppError):
    """表达式、数字或输入文件格式错误。"""


class FileError(ArithmeticAppError):
    """输入或输出文件无法读取/写入。"""
