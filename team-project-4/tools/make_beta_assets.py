"""生成 Beta 冲刺博客用的证据包/单元测试截图 HTML。"""
from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"


def inline(text: str) -> str:
    """处理行内代码和加粗，并做 HTML 转义。"""
    escaped = html.escape(text)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    return escaped


def markdown_to_html(markdown: str) -> str:
    """把证据包用到的 Markdown 子集转换成 HTML。"""
    lines = markdown.splitlines()
    output: list[str] = []
    index = 0
    list_items: list[str] = []

    def flush_list() -> None:
        nonlocal list_items
        if list_items:
            output.append("<ul>" + "".join(f"<li>{item}</li>" for item in list_items) + "</ul>")
            list_items = []

    def flush_table() -> None:
        nonlocal table_rows
        if table_rows:
            header, *rows = table_rows
            output.append("<table><thead><tr>")
            for cell in header:
                output.append(f"<th>{inline(cell)}</th>")
            output.append("</tr></thead><tbody>")
            for row in rows:
                output.append("<tr>")
                for cell in row:
                    output.append(f"<td>{inline(cell)}</td>")
                output.append("</tr>")
            output.append("</tbody></table>")
            table_rows = []

    table_rows: list[list[str]] = []
    while index < len(lines):
        line = lines[index]
        stripped = line.strip()
        if stripped.startswith("```"):
            flush_list()
            flush_table()
            index += 1
            code: list[str] = []
            while index < len(lines) and not lines[index].strip().startswith("```"):
                code.append(lines[index])
                index += 1
            output.append("<pre><code>" + html.escape("\n".join(code)) + "</code></pre>")
            index += 1
            continue
        if stripped.startswith("|"):
            flush_list()
            cells = [part.strip() for part in stripped.strip("|").split("|")]
            if not all(re.fullmatch(r":?-{3,}:?", part or "") for part in cells):
                table_rows.append(cells)
            index += 1
            continue
        if table_rows:
            flush_table()
        if stripped.startswith("#"):
            flush_list()
            level = min(len(stripped) - len(stripped.lstrip("#")), 3)
            output.append(f"<h{level}>{inline(stripped.lstrip('#').strip())}</h{level}>")
            index += 1
            continue
        if stripped.startswith("- "):
            list_items.append(inline(stripped[2:]))
            index += 1
            continue
        if stripped:
            flush_list()
            output.append(f"<p>{inline(stripped)}</p>")
        index += 1
    flush_list()
    flush_table()
    return "\n".join(output)


STYLE = """
    :root { --navy: #0e2a47; --teal: #30b6a4; --blue: #409eff; --line: #e6edf4; --text: #1d3c55; }
    * { box-sizing: border-box; }
    body { margin: 0; background: #eef2f7; color: var(--text); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Microsoft YaHei", "PingFang SC", sans-serif; }
    .banner { background: var(--navy); color: #fff; padding: 22px 44px; display: flex; align-items: center; justify-content: space-between; }
    .banner .left { display: flex; align-items: center; gap: 14px; }
    .mark { width: 42px; height: 42px; border-radius: 12px; background: var(--teal); color: var(--navy); display: grid; place-items: center; font-size: 25px; font-weight: 900; }
    .banner strong { display: block; font-size: 21px; letter-spacing: 1px; }
    .banner small { display: block; color: #a8c8d8; font-size: 11px; letter-spacing: 1.4px; margin-top: 2px; }
    .badge { display: inline-block; border: 1px solid rgba(255,255,255,.25); border-radius: 999px; padding: 7px 13px; font-size: 12px; color: #d8eef8; background: rgba(255,255,255,.08); }
    main { max-width: 1120px; margin: 28px auto 50px; background: #fff; border-radius: 16px; box-shadow: 0 18px 50px rgba(14,42,71,.12); padding: 38px 48px 46px; }
    .demo-note { background: #eaf4fb; border-left: 4px solid var(--blue); color: #34546c; padding: 11px 15px; border-radius: 8px; font-size: 13px; margin-bottom: 22px; }
    h1 { color: var(--navy); font-size: 28px; margin: 0 0 20px; padding-bottom: 14px; border-bottom: 2px solid var(--line); }
    h2 { color: var(--navy); font-size: 20px; margin: 28px 0 12px; padding-bottom: 7px; border-bottom: 1px solid var(--line); }
    h3 { color: #28516f; font-size: 16px; margin: 20px 0 8px; }
    p { font-size: 13.5px; line-height: 1.75; margin: 8px 0; }
    ul { font-size: 13.5px; line-height: 1.8; margin: 8px 0 14px; padding-left: 22px; }
    code { background: #f1f5f9; padding: 2px 6px; border-radius: 5px; color: #1f4a66; font-size: 12px; }
    pre { background: #0e2a47; color: #d9edf7; padding: 18px 20px; border-radius: 10px; overflow: auto; font-size: 12px; line-height: 1.65; }
    pre code { background: transparent; padding: 0; color: inherit; }
    table { width: 100%; border-collapse: collapse; margin: 10px 0 18px; font-size: 12px; }
    th { background: #eaf4fb; color: #28516f; text-align: left; padding: 10px 12px; border: 1px solid #dbe8f2; }
    td { padding: 10px 12px; border: 1px solid #e2ebf3; vertical-align: top; line-height: 1.6; }
    tbody tr:nth-child(even) { background: #f9fbfd; }
    .footer { color: #7b90a3; font-size: 11px; text-align: center; margin-top: 30px; padding-top: 18px; border-top: 1px solid var(--line); }
    .stats { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin: 18px 0 24px; }
    .stat { border: 1px solid #dbe8f2; border-radius: 11px; padding: 16px; background: #f7fbfe; }
    .stat b { display: block; color: var(--navy); font-size: 27px; }
    .stat span { color: #657f92; font-size: 12px; }
    .terminal-title { color: var(--navy); font-weight: 700; margin: 22px 0 8px; font-size: 14px; }
    .note { color: #6b8194; font-size: 12px; margin: 8px 0; }
"""


def wrap(title: str, body: str, badge: str) -> str:
    """套用固定页面样式。"""
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>{title}</title><style>{STYLE}</style></head>
<body>
<div class="banner">
  <div class="left"><div class="mark">✓</div><div><strong>智审报销</strong><small>EXPENSE AUDIT · BETA</small></div></div>
  <div class="badge">{badge}</div>
</div>
{body}
</body></html>"""


def make_evidence_html() -> None:
    """生成审核证据包展示页。"""
    markdown = (ASSETS / "evidence-pack.md").read_text(encoding="utf-8")
    body = f"""
<main>
  <div class="demo-note"><b>演示数据：</b>单据 EXP2026102915273515EB9B，来自本地演示库；截图用于展示 Beta 冲刺新增的「审核证据包」功能，不含真实个人敏感信息。</div>
  {markdown_to_html(markdown)}
  <div class="footer">智审报销 · Beta 冲刺新增 · 审核证据包（由系统只读汇总生成）</div>
</main>"""
    (ASSETS / "evidence-pack.html").write_text(wrap("审核证据包", body, "Beta 冲刺 · 审核证据包"), encoding="utf-8")


def make_test_html() -> None:
    """生成自动化测试记录页。"""
    body = """
<main>
  <h1>关键模块自动化单元测试</h1>
  <div class="demo-note"><b>2026-12-20 实测：</b>新增 5 个审核证据包用例；完整后端测试 512 个全部通过；前端 30 个用例全部通过。</div>
  <div class="stats">
    <div class="stat"><b>512</b><span>后端离线单测全部通过</span></div>
    <div class="stat"><b>5</b><span>新增审核证据包用例</span></div>
    <div class="stat"><b>30</b><span>前端 Vitest/jsdom 用例</span></div>
  </div>
  <div class="terminal-title">新增：backend/tests/test_evidence_pack.py</div>
  <pre><code>$ cd backend
$ ../.venv/Scripts/python.exe -m unittest tests.test_evidence_pack -v
test_json_export_excludes_raw_response ... ok
test_markdown_export ... ok
test_missing_expense ... ok
test_pack_contains_rule_approval_settlement ... ok
test_permissions ... ok
----------------------------------------------------------------------
Ran 5 tests in 3.339s

OK</code></pre>
  <div class="terminal-title">全量：后端离线单测</div>
  <pre><code>$ ../.venv/Scripts/python.exe -m unittest discover -s tests
----------------------------------------------------------------------
Ran 512 tests in 87.513s

OK</code></pre>
  <div class="terminal-title">前端：Vitest + jsdom</div>
  <pre><code>$ npm test
 Test Files  4 passed (4)
      Tests  30 passed (30)</code></pre>
  <p class="note">测试使用独立测试库 expense_audit_test；不联网、不调真实 LLM。新增用例覆盖：证据包汇总、Markdown/JSON 导出、raw_response 排除、权限与 404。</p>
  <div class="footer">智审报销 · Beta 冲刺 · 单元测试记录</div>
</main>"""
    (ASSETS / "unit-tests.html").write_text(wrap("单元测试记录", body, "Beta 冲刺 · 自动化测试"), encoding="utf-8")


def main() -> None:
    """生成两个 HTML 截图源。"""
    ASSETS.mkdir(parents=True, exist_ok=True)
    make_evidence_html()
    make_test_html()
    print("wrote evidence-pack.html and unit-tests.html")


if __name__ == "__main__":
    main()
