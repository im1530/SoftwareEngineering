"""命令行对话界面。"""
from __future__ import annotations

import uuid
from typing import Callable

from expense_agent import operations
from expense_agent.dataset import ExpenseDataset
from expense_agent.errors import AgentAppError
from expense_agent.graph import AgentTurn, ExpenseAgent


def print_turn(turn: AgentTurn, *, output: Callable[[str], None] = print) -> None:
    """打印本轮工具轨迹和最终报告。"""
    for step in turn.trace:
        output(f"[工具] {step['tool']}({step['args']})")
        if step.get("result") is not None:
            result = str(step["result"])
            if len(result) > 500:
                result = result[:500] + "..."
            output(f"[结果] {result}")
    output("")
    output(f"Agent> {turn.report}")
    output(f"(模型：{turn.model}，tokens：{turn.prompt_tokens}+{turn.completion_tokens})")
    output("")


def run_once(
    agent: ExpenseAgent,
    question: str,
    *,
    thread_id: str | None = None,
    output: Callable[[str], None] = print,
) -> AgentTurn:
    """执行一次问答并打印结果。"""
    turn = agent.run_turn(question, thread_id=thread_id or uuid.uuid4().hex)
    print_turn(turn, output=output)
    return turn


def run_interactive(
    agent: ExpenseAgent,
    dataset: ExpenseDataset,
    *,
    input_func: Callable[[str], str] = input,
    output: Callable[[str], None] = print,
    thread_id: str | None = None,
) -> None:
    """可多轮对话的交互式 CLI。"""
    current_thread = thread_id or uuid.uuid4().hex
    output("报销核查 Agent v0.1（本地演示数据，DeepSeek 对话）")
    output("命令：/list 查看单据，/reset 清空上下文，/help 帮助，/exit 退出")
    output("")
    while True:
        try:
            line = input_func("你> ")
        except (EOFError, KeyboardInterrupt):
            output("")
            break
        line = line.strip()
        if not line:
            continue
        if line in {"/exit", "exit", "quit"}:
            break
        if line == "/help":
            _print_help(output)
            continue
        if line == "/reset":
            current_thread = uuid.uuid4().hex
            output("已开始新的对话上下文。")
            output("")
            continue
        if line == "/list":
            for expense in operations.list_expenses(dataset):
                output(
                    f"#{expense['id']} {expense['title']} / {expense['user_name']} / "
                    f"{expense['total_amount']} / {expense['status']}"
                )
            output("")
            continue
        try:
            turn = agent.run_turn(line, thread_id=current_thread)
        except AgentAppError as exc:
            output(f"错误：{exc}")
            continue
        print_turn(turn, output=output)


def _print_help(output: Callable[[str], None]) -> None:
    """打印 CLI 命令说明。"""
    output("直接输入自然语言问题，例如：帮我核查 25 号报销单，重点看发票金额。")
    output("/list 查看可用单据；/reset 清空多轮上下文；/exit 退出。")
    output("")
