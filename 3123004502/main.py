"""命令行入口：计算两篇文本的重复率并写入答案文件。"""
from __future__ import annotations

import sys
from typing import Sequence

from papercheck.errors import PaperCheckError
from papercheck.reader import read_text
from papercheck.similarity import similarity
from papercheck.text import normalize_text
from papercheck.writer import write_answer

USAGE = "python main.py <原文文件> <抄袭版论文文件> <答案文件>"


def main(argv: Sequence[str] | None = None) -> int:
    """解析参数、执行查重流程并返回进程退出码。"""
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 3:
        print(f"用法：{USAGE}", file=sys.stderr)
        return 2

    original_path, copied_path, answer_path = args
    try:
        original = normalize_text(read_text(original_path))
        copied = normalize_text(read_text(copied_path))
        score = similarity(original, copied)
        write_answer(answer_path, score)
    except PaperCheckError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1
    except Exception as exc:  # pylint: disable=broad-exception-caught
        print(f"错误：{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
