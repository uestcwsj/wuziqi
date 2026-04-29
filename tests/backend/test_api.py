from fastapi.testclient import TestClient

from backend.app.game import create_board, place_stone
from backend.app.main import app


client = TestClient(app)


def test_health_check_returns_ok():
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_new_game_api_contract():
    response = client.post("/api/new-game", json={"difficulty": "medium"})

    assert response.status_code == 200
    body = response.json()
    assert len(body["board"]) == 15
    assert body["current_turn"] == "black"
    assert body["winner"] is None
    assert body["is_draw"] is False
    assert body["message"] == "new game started"


def test_player_move_returns_computer_response():
    response = client.post(
        "/api/player-move",
        json={"board": create_board(), "row": 7, "col": 7, "difficulty": "medium"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["board"][7][7] == "black"
    assert body["computer_move"] is not None
    assert body["winner"] is None


def test_player_winning_move_does_not_trigger_computer_move():
    board = create_board()
    for col in range(4):
        board = place_stone(board, 7, col, "black")
    for col in range(4):
        board = place_stone(board, 8, col, "white")

    response = client.post(
        "/api/player-move",
        json={"board": board, "row": 7, "col": 4, "difficulty": "hard"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["winner"] == "black"
    assert body["computer_move"] is None


def test_player_move_out_of_bounds_returns_400():
    response = client.post(
        "/api/player-move",
        json={"board": create_board(), "row": -1, "col": 7, "difficulty": "medium"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "position is out of bounds"


def test_player_move_api_keeps_existing_stones():
    board = place_stone(create_board(), 1, 1, "black")

    response = client.post(
        "/api/player-move",
        json={"board": board, "row": 2, "col": 2, "difficulty": "easy"},
    )

    assert response.status_code == 200
    assert response.json()["board"][1][1] == "black"


def test_api_response_shape_stable():
    response = client.post(
        "/api/player-move",
        json={"board": create_board(), "row": 7, "col": 7, "difficulty": "easy"},
    )

    assert set(response.json().keys()) == {
        "board",
        "player_move",
        "computer_move",
        "winner",
        "is_draw",
        "message",
    }


def test_player_move_rejects_impossible_board_counts():
    board = create_board()
    board[0][0] = "white"
    board[0][1] = "white"

    response = client.post(
        "/api/player-move",
        json={"board": board, "row": 7, "col": 7, "difficulty": "medium"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "invalid piece counts"


def test_api_rejects_board_with_existing_winner():
    board = create_board()
    for col in range(5):
        board = place_stone(board, 0, col, "black")
    board = place_stone(board, 1, 0, "white")

    response = client.post(
        "/api/player-move",
        json={"board": board, "row": 7, "col": 7, "difficulty": "medium"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "game is already over"


def test_player_move_accepts_valid_board():
    board = create_board()
    board = place_stone(board, 7, 7, "black")
    board = place_stone(board, 7, 8, "white")

    response = client.post(
        "/api/player-move",
        json={"board": board, "row": 8, "col": 8, "difficulty": "medium"},
    )

    assert response.status_code == 200


def test_player_move_accepts_corner_move():
    board = create_board()

    response = client.post(
        "/api/player-move",
        json={"board": board, "row": 0, "col": 0, "difficulty": "easy"},
    )

    assert response.status_code == 200
    assert response.json()["board"][0][0] == "black"
