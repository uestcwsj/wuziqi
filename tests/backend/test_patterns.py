import pytest

from backend.app.game import create_board, place_stone
from backend.app.patterns import Pattern, classify_move, score_move


def test_detect_open_four():
    board = create_board()
    for col in range(4, 7):
        board = place_stone(board, 7, col, "white")

    assert classify_move(board, 7, 7, "white").best_pattern == Pattern.OPEN_FOUR


def test_detect_blocked_four_at_edge():
    board = create_board()
    for col in range(0, 3):
        board = place_stone(board, 0, col, "black")

    assert classify_move(board, 0, 3, "black").best_pattern == Pattern.BLOCKED_FOUR


def test_open_three_score_lower_than_open_four():
    board = create_board()
    board = place_stone(board, 7, 7, "white")
    board = place_stone(board, 7, 8, "white")

    open_three_score = score_move(board, 7, 9, "white")
    open_four_score = score_move(place_stone(board, 7, 9, "white"), 7, 10, "white")

    assert open_three_score < open_four_score


def test_pattern_rejects_invalid_piece():
    board = create_board()

    with pytest.raises(ValueError, match="invalid piece"):
        classify_move(board, 7, 7, "red")


def test_detect_open_three():
    board = create_board()
    board = place_stone(board, 7, 7, "black")
    board = place_stone(board, 7, 8, "black")

    result = classify_move(board, 7, 9, "black")

    assert result.best_pattern == Pattern.OPEN_THREE


def test_pattern_at_board_edge_is_blocked():
    board = create_board()
    board = place_stone(board, 0, 13, "white")
    board = place_stone(board, 0, 14, "white")

    result = classify_move(board, 0, 12, "white")

    assert result.best_pattern == Pattern.BLOCKED_THREE


def test_five_has_highest_score():
    board = create_board()
    for col in range(4):
        board = place_stone(board, 5, col, "black")

    score = score_move(board, 5, 4, "black")

    # Five should score at least 1_000_000
    assert score >= 1_000_000
