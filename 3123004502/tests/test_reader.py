"""文件读取、编码兼容和 HTML 正文提取测试。"""
from __future__ import annotations

import codecs
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from papercheck.errors import FileReadError
from papercheck.reader import read_text


class ReaderTests(unittest.TestCase):
    """覆盖常见输入格式和读取异常。"""

    def setUp(self) -> None:
        """每个用例准备一个独立临时目录。"""
        self._temp = tempfile.mkdtemp()
        self.root = Path(self._temp)

    def tearDown(self) -> None:
        """清理临时目录。"""
        shutil.rmtree(self._temp, ignore_errors=True)

    def test_reads_plain_utf8(self) -> None:
        """普通 UTF-8 文本可读。"""
        path = self.root / "plain.txt"
        path.write_bytes("中文论文内容\nEnglish text".encode("utf-8"))
        self.assertEqual(read_text(str(path)), "中文论文内容\nEnglish text")

    def test_reads_gb18030(self) -> None:
        """GB18030 编码文本可读。"""
        path = self.root / "gb.txt"
        path.write_bytes("论文查重程序".encode("gb18030"))
        self.assertEqual(read_text(str(path)), "论文查重程序")

    def test_reads_utf16_with_bom(self) -> None:
        """UTF-16 文本可通过 BOM 识别。"""
        path = self.root / "utf16.txt"
        path.write_text("论文查重程序", encoding="utf-16")
        self.assertEqual(read_text(str(path)), "论文查重程序")

    def test_removes_utf8_bom(self) -> None:
        """UTF-8 BOM 不进入正文。"""
        path = self.root / "bom.txt"
        path.write_text("正文内容", encoding="utf-8-sig")
        self.assertEqual(read_text(str(path)), "正文内容")

    def test_extracts_github_blob_cells(self) -> None:
        """GitHub 代码页只提取 blob-code 单元格。"""
        path = self.root / "github.html"
        page = (
            "<html><body><div>GitHub navigation</div>"
            '<table><tr><td class="blob-code blob-code-inner">第一段</td></tr>'
            '<tr><td class="blob-code blob-code-inner"><span>第二段</span></td></tr>'
            "</table></body></html>"
        )
        path.write_text(page, encoding="utf-8")
        self.assertEqual(read_text(str(path)), "第一段\n第二段")

    def test_strips_generic_html(self) -> None:
        """非代码页 HTML 去掉标签、脚本和英文导航。"""
        path = self.root / "page.html"
        page = (
            "<html><body><script>var x = 1;</script><style>.x{}</style>"
            "<div>GitHub navigation</div><p>真正的正文第一段</p>"
            "<p>真正的正文第二段</p></body></html>"
        )
        path.write_text(page, encoding="utf-8")
        self.assertEqual(read_text(str(path)), "真正的正文第一段真正的正文第二段")

    def test_english_dominant_html_keeps_ascii(self) -> None:
        """英文为主的 HTML 不删除英文字符。"""
        path = self.root / "english.html"
        path.write_text("<html><body><p>中文ABC</p></body></html>", encoding="utf-8")
        self.assertEqual(read_text(str(path)), "中文ABC")

    def test_bom_utf16_invalid_bytes_raises(self) -> None:
        """UTF-16 BOM 后字节不合法时继续尝试其他编码，最终报错。"""
        path = self.root / "bad16.bin"
        path.write_bytes(codecs.BOM_UTF16_LE + b"\x00")
        with self.assertRaises(FileReadError):
            read_text(str(path))

    def test_read_bytes_oserror_is_wrapped(self) -> None:
        """读盘失败会被包装成 FileReadError。"""
        path = self.root / "x.txt"
        path.write_text("内容", encoding="utf-8")
        with mock.patch.object(Path, "read_bytes", side_effect=OSError("设备不可用")):
            with self.assertRaises(FileReadError):
                read_text(str(path))

    def test_missing_file_raises(self) -> None:
        """不存在的输入文件抛出 FileReadError。"""
        with self.assertRaises(FileReadError):
            read_text(str(self.root / "missing.txt"))

    def test_directory_raises(self) -> None:
        """目录不能作为输入文件。"""
        with self.assertRaises(FileReadError):
            read_text(str(self.root))

    def test_unrecognized_encoding_raises(self) -> None:
        """三种编码都失败时抛出 FileReadError。"""
        path = self.root / "broken.bin"
        path.write_bytes(b"\x81")
        with self.assertRaises(FileReadError):
            read_text(str(path))


if __name__ == "__main__":
    unittest.main()
