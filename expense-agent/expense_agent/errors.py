"""项目内可预期错误的异常体系。"""
from __future__ import annotations


class AgentAppError(Exception):
    """所有可预期错误的基类。"""


class AgentConfigError(AgentAppError):
    """API Key、模型或依赖配置缺失。"""


class DataError(AgentAppError):
    """本地演示数据或制度文件无法加载。"""


class AgentRunError(AgentAppError):
    """Agent 运行失败、超时或没有输出最终报告。"""
