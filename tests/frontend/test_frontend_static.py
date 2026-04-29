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


def test_frontend_index_served_from_root():
    response = client.get("/")

    assert response.status_code == 200
    assert "五子棋" in response.text


def test_static_assets_are_served():
    assert client.get("/styles.css").status_code == 200
    assert client.get("/app.js").status_code == 200


def test_board_has_intersection_layout_class():
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (ROOT / "frontend" / "styles.css").read_text(encoding="utf-8")

    assert "intersection-board" in html
    assert "--cell-gap" in css
    assert "transform: translate(-50%, -50%)" in css


def test_stones_render_on_intersections_not_cells():
    css = (ROOT / "frontend" / "styles.css").read_text(encoding="utf-8")

    assert ".cell.black::after" in css
    assert ".cell.white::after" in css
    assert "left: 50%" in css
    assert "top: 50%" in css
