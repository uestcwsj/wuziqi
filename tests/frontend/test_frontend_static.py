from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.main import app


ROOT = Path(__file__).resolve().parents[2]
client = TestClient(app)


def test_index_contains_board_and_controls():
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")

    assert 'id="board"' in html
    assert 'id="difficulty"' in html
    assert 'id="restart"' in html
    assert 'id="status"' in html


def test_board_cells_use_data_row_and_col():
    js = (ROOT / "frontend" / "app.js").read_text(encoding="utf-8")

    assert "dataset.row" in js
    assert "dataset.col" in js


def test_frontend_references_current_asset_names():
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")

    assert "styles.css" in html
    assert "app.js" in html


def test_missing_static_file_returns_404():
    response = client.get("/missing-file.css")

    assert response.status_code == 404
