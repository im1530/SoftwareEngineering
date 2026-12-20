"""报销核查智能体入口：交互式对话或单次问答。"""
from __future__ import annotations

import argparse
import sys
from typing import Sequence

from expense_agent.chat import run_interactive, run_once
from expense_agent.config import load_settings
from expense_agent.dataset import ExpenseDataset
from expense_agent.errors import AgentAppError, AgentRunError
from expense_agent.graph import ExpenseAgent


def build_parser() -> argparse.ArgumentParser:
    """构造命令行参数解析器。"""
    parser = argparse.ArgumentParser(
        prog="main.py",
        description="能说会做的报销核查 Agent（本地精简版，只做调查取证）。",
    )
    parser.add_argument("-q", "--question", help="单次提问；不填则进入交互式对话")
    parser.add_argument("--data-dir", help="演示数据目录（默认 expense-agent/data）")
    parser.add_argument("--thread-id", help="多轮会话 ID（默认自动生成）")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """加载配置和数据，启动 Agent。"""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        settings = load_settings()
        dataset = ExpenseDataset.load(args.data_dir)
        agent = ExpenseAgent(dataset, settings)
        if args.question:
            run_once(agent, args.question, thread_id=args.thread_id)
        else:
            run_interactive(agent, dataset, thread_id=args.thread_id)
    except AgentAppError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1 if isinstance(exc, AgentRunError) else 2
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
