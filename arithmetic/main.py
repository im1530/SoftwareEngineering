"""命令行入口：生成四则运算题目，或对题目/答案文件判卷。"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from arithmetic_app.errors import ArithmeticAppError
from arithmetic_app.file_io import write_questions
from arithmetic_app.generator import generate_questions
from arithmetic_app.grader import grade_files, write_grade_file


def _build_parser() -> argparse.ArgumentParser:
    """构造命令行参数解析器。"""
    parser = argparse.ArgumentParser(
        prog="main.py",
        description="自动生成小学四则运算题目，或对题目和答案文件判卷。",
    )
    parser.add_argument("-n", type=int, help="生成题目的个数")
    parser.add_argument("-r", type=int, help="数值范围（不含上界）")
    parser.add_argument("-e", metavar="EXERCISE", help="待判卷的题目文件")
    parser.add_argument("-a", metavar="ANSWER", help="待判卷的答案文件")
    return parser


def _generate(args: argparse.Namespace, parser: argparse.ArgumentParser) -> int:
    """执行生成模式，成功返回 0，参数错误返回 2。"""
    if args.n is None or args.r is None:
        print("错误：生成模式必须同时提供 -n 和 -r。", file=sys.stderr)
        parser.print_help()
        return 2
    if args.n < 1 or args.r < 1:
        print("错误：-n 和 -r 都必须是正整数。", file=sys.stderr)
        parser.print_help()
        return 2

    questions = generate_questions(args.n, args.r)
    current = Path.cwd()
    write_questions(
        current / "Exercises.txt",
        current / "Answers.txt",
        questions,
    )
    print(f"已生成 {args.n} 道题目：Exercises.txt、Answers.txt")
    return 0


def _grade(args: argparse.Namespace, parser: argparse.ArgumentParser) -> int:
    """执行判卷模式，成功返回 0，参数错误返回 2。"""
    if args.e is None or args.a is None:
        print("错误：判卷模式必须同时提供 -e 和 -a。", file=sys.stderr)
        parser.print_help()
        return 2

    result = grade_files(args.e, args.a)
    write_grade_file(Path.cwd() / "Grade.txt", result)
    print(
        f"已判卷：Correct {len(result.correct)}，Wrong {len(result.wrong)}，"
        "结果见 Grade.txt"
    )
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """解析参数、分发到生成或判卷模式。"""
    parser = _build_parser()
    args = parser.parse_args(argv)

    generate_requested = args.n is not None or args.r is not None
    grade_requested = args.e is not None or args.a is not None
    if not generate_requested and not grade_requested:
        parser.print_help()
        return 2

    try:
        if generate_requested:
            code = _generate(args, parser)
            if code:
                return code
        if grade_requested:
            code = _grade(args, parser)
            if code:
                return code
    except (ArithmeticAppError, OSError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
