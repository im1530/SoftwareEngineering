"""边界条件和格式化函数的补充测试。"""
from __future__ import annotations

import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest import mock

from papercheck.errors import AnswerWriteError
from papercheck.similarity import (
    cosine_similarity,
    count_ngrams,
    similarity,
    similarity_details,
)
from papercheck.writer import format_score, write_answer


class EdgeCaseTests(unittest.TestCase):
    """覆盖短文本、越界值和写入失败等边界。"""

    def test_short_identical_text_scores_one(self) -> None:
        """只有一个字符时只使用一阶 n-gram，相同文本仍为 1。"""
        self.assertAlmostEqual(similarity("甲", "甲"), 1.0, places=12)

    def test_short_different_text_scores_zero(self) -> None:
        """只有一个字符且不同时为 0。"""
        self.assertEqual(similarity("甲", "乙"), 0.0)

    def test_similarity_details_keys(self) -> None:
        """长文本应返回 1~4 阶明细，短文本只返回可用阶数。"""
        self.assertEqual(sorted(similarity_details("甲乙丙丁戊", "甲乙丙丁戊")), [1, 2, 3, 4])
        self.assertEqual(similarity_details("甲", "甲"), {1: 1.0})

    def test_count_ngrams_rejects_zero(self) -> None:
        """非法阶数抛出 ValueError。"""
        with self.assertRaises(ValueError):
            count_ngrams("abc", 0)

    def test_count_ngrams_shorter_than_n(self) -> None:
        """文本比 n 短时返回空频次表。"""
        self.assertEqual(count_ngrams("ab", 4), {})

    def test_format_score_clamps(self) -> None:
        """分数越界时夹到 [0, 1]。"""
        self.assertEqual(format_score(1.4), "1.00")
        self.assertEqual(format_score(-0.2), "0.00")

    def test_cosine_empty_vectors(self) -> None:
        """空频次向量的余弦为 0。"""
        self.assertEqual(cosine_similarity(Counter(), Counter({"a": 1})), 0.0)

    def test_write_answer_directory_raises(self) -> None:
        """答案路径是目录时抛 AnswerWriteError。"""
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(AnswerWriteError):
                write_answer(temp, 0.5)

    def test_write_answer_oserror_is_wrapped(self) -> None:
        """写盘失败会被包装成 AnswerWriteError。"""
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "ans.txt"
            with mock.patch.object(Path, "write_text", side_effect=OSError("磁盘只读")):
                with self.assertRaises(AnswerWriteError):
                    write_answer(str(path), 0.5)

    def test_write_answer_overwrites(self) -> None:
        """重复写入时覆盖旧答案。"""
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "ans.txt"
            write_answer(str(path), 0.5)
            write_answer(str(path), 0.75)
            self.assertEqual(path.read_text(encoding="utf-8"), "0.75\n")


if __name__ == "__main__":
    unittest.main()
