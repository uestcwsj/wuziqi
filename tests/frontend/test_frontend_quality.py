import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
USER_FACING_FILES = [
    ROOT / "README.md",
    ROOT / "frontend" / "index.html",
    ROOT / "frontend" / "app.js",
]


def test_javascript_syntax_is_valid():
    result = subprocess.run(
        ["node", "--check", str(ROOT / "frontend" / "app.js")],
        capture_output=True,
        text=True,
        check=False,
    )
    # If node is not available, skip
    if result.returncode != 0 and "node" in result.stderr.lower():
        import pytest
        pytest.skip("Node.js not available")

    assert result.returncode == 0, result.stderr


def test_frontend_contains_readable_chinese_labels():
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    js = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")

    assert "五子棋" in html
    assert "简单" in html
    assert "中等" in html
    assert "困难" in html
    assert "轮到你了" in js
    assert "无法连接后端" in js


def test_no_mojibake_tokens_in_user_facing_files():
    suspicious = ["浜", "锛", "绠", "鍥", "杞", "骞", "鐢"]
    for path in USER_FACING_FILES:
        text = path.read_text(encoding="utf-8")
        assert not any(token in text for token in suspicious), str(path)
