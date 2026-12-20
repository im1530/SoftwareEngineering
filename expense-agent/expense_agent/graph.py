"""LangGraph ReAct 报销核查 Agent。"""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from langchain_core.messages import AIMessage, ToolMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import create_react_agent

from expense_agent.config import Settings
from expense_agent.dataset import ExpenseDataset
from expense_agent.errors import AgentConfigError, AgentRunError
from expense_agent.tools import MAX_TOOL_CALLS, ToolBudget, build_tools

SYSTEM_PROMPT = """你是报销审核的“核查 Agent”，只负责调查取证，不负责审批决定。

你可以使用以下只读工具：
- list_expenses：查看当前演示数据里有哪些单据；
- get_expense_overview：查看单据、明细和已有规则命中；
- search_policy：检索制度条款；
- find_similar_expenses：查找同人、同日、同类别、同金额的历史单据；
- get_approval_trail：查看审批轨迹；
- check_invoice_duplicate：检查发票号是否在同一提交人的其他单据出现。

工作规则：
1. 先用工具核实，再下结论；不要编造单据内容、金额、条款编号。
2. 优先查单据概览、规则命中、制度条款、历史同类单；需要时再查审批轨迹和发票号。
3. 每轮最多调用 4 次工具；信息足够就立即结束，不要凑步骤。
4. 工具返回错误时说明“该项核查失败”，不要假装查到。
5. 最终用中文输出简洁报告：已核实事实、疑点、对应制度条款、建议审批人核对什么。
6. 不要给出“通过/驳回/付款”的最终决定，只给核查建议。
7. 当前演示数据只有单据 20~25；如果用户没有说明单据号，先调用 list_expenses 询问。"""


@dataclass(frozen=True)
class AgentTurn:
    """一轮对话的结果。"""

    report: str
    trace: list[dict[str, Any]]
    prompt_tokens: int
    completion_tokens: int
    model: str


class ExpenseAgent:
    """带多轮记忆的报销核查 Agent。"""

    def __init__(
        self,
        dataset: ExpenseDataset,
        settings: Settings,
        *,
        max_steps: int = MAX_TOOL_CALLS,
        graph: Any | None = None,
    ):
        self.dataset = dataset
        self.settings = settings
        self.max_steps = max_steps
        self._budget = ToolBudget(max_steps)
        self._checkpointer = MemorySaver()
        self._graph = graph or self._build_graph()

    def _build_graph(self):
        """构造 DeepSeek + ReAct 图，使用 MemorySaver 保存多轮消息。"""
        if not self.settings.api_key:
            raise AgentConfigError("未配置 DEEPSEEK_API_KEY，无法调用模型")
        model = ChatOpenAI(
            model=self.settings.model,
            api_key=self.settings.api_key,
            base_url=self.settings.base_url,
            temperature=0,
            timeout=self.settings.timeout_seconds,
            max_retries=0,
        )
        return create_react_agent(
            model,
            build_tools(self.dataset, self._budget),
            prompt=SYSTEM_PROMPT,
            checkpointer=self._checkpointer,
        )

    def run_turn(self, question: str, *, thread_id: str = "default") -> AgentTurn:
        """执行一轮对话；checkpointer 保留同一 thread_id 的多轮上下文。"""
        if not question.strip():
            raise AgentRunError("问题不能为空")
        self._budget.reset()
        config = {
            "configurable": {"thread_id": thread_id},
            "recursion_limit": max(6, self.max_steps * 2 + 2),
        }
        before = self._message_count(config)
        try:
            result = self._graph.invoke(
                {"messages": [{"role": "user", "content": question}]},
                config=config,
            )
        except Exception as exc:  # pylint: disable=broad-exception-caught
            raise AgentRunError(f"Agent 运行失败：{type(exc).__name__}: {exc}") from exc

        messages = result.get("messages", []) if isinstance(result, dict) else []
        new_messages = messages[before:]
        parsed = self.parse_messages(new_messages)
        if not parsed.report:
            raise AgentRunError("Agent 没有输出最终报告")
        return parsed

    def _message_count(self, config: dict) -> int:
        """读取当前 thread 已有的消息数量。"""
        try:
            snapshot = self._graph.get_state(config)
        except Exception:  # pylint: disable=broad-exception-caught
            return 0
        values = getattr(snapshot, "values", None) or {}
        return len(values.get("messages", []))

    def parse_messages(self, messages: list[Any]) -> AgentTurn:
        """从本轮消息中提取最终报告、工具调用轨迹和 token。"""
        report = ""
        trace: list[dict[str, Any]] = []
        by_call_id: dict[str, dict[str, Any]] = {}
        prompt_tokens = 0
        completion_tokens = 0

        for message in messages:
            usage = (getattr(message, "response_metadata", None) or {}).get("token_usage") or {}
            prompt_tokens += int(usage.get("prompt_tokens") or 0)
            completion_tokens += int(usage.get("completion_tokens") or 0)

            if isinstance(message, AIMessage):
                for call in message.tool_calls or []:
                    step = {
                        "tool": call.get("name"),
                        "args": call.get("args") or {},
                        "status": "called",
                        "result": None,
                    }
                    trace.append(step)
                    if call.get("id"):
                        by_call_id[call["id"]] = step
                if message.content and not message.tool_calls:
                    report = (
                        message.content
                        if isinstance(message.content, str)
                        else json.dumps(message.content, ensure_ascii=False)
                    )
            elif isinstance(message, ToolMessage):
                step = by_call_id.get(getattr(message, "tool_call_id", ""))
                if step is not None:
                    step["status"] = getattr(message, "status", "success") or "success"
                    step["result"] = str(message.content)[:500]

        return AgentTurn(
            report=report.strip(),
            trace=trace,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            model=self.settings.model,
        )
