import pytest

from backend.app.game import (
    BOARD_SIZE,
    check_winner,
    create_board,
    is_draw,
    place_stone,
    validate_board,
)


def test_new_board_has_15_by_15_empty_cells():
    board = create_board()

    assert len(board) == 15
    assert all(len(row) == 15 for row in board)
    assert all(cell == "" for row in board for cell in row)


def test_place_black_stone_on_empty_cell():
    board = create_board()

    updated = place_stone(board, 7, 7, "black")

    assert updated[7][7] == "black"
    assert board[7][7] == ""


def test_place_stone_at_four_corners():
    board = create_board()

    for row, col in [(0, 0), (0, BOARD_SIZE - 1), (BOARD_SIZE - 1, 0), (BOARD_SIZE - 1, BOARD_SIZE - 1)]:
        board = place_stone(board, row, col, "black")
        assert board[row][col] == "black"


def test_reject_occupied_cell():
    board = place_stone(create_board(), 7, 7, "black")

    with pytest.raises(ValueError, match="cell is already occupied"):
        place_stone(board, 7, 7, "white")


def test_invalid_board_size_is_rejected():
    board = [[""]]

    with pytest.raises(ValueError, match="board must be 15x15"):
        validate_board(board)


def test_reject_unknown_piece_value():
    board = create_board()
    board[0][0] = "red"

    with pytest.raises(ValueError, match="invalid cell value"):
        validate_board(board)


def test_board_full_without_winner_is_draw():
    board = [["black" if (row + col) % 2 == 0 else "white" for col in range(BOARD_SIZE)] for row in range(BOARD_SIZE)]

    assert is_draw(board) is True


def test_detect_horizontal_win():
    board = create_board()
    for col in range(2, 7):
        board = place_stone(board, 5, col, "black")

    assert check_winner(board) == "black"


def test_detect_vertical_win():
    board = create_board()
    for row in range(3, 8):
        board = place_stone(board, row, 4, "white")

    assert check_winner(board) == "white"


def test_detect_diagonal_win():
    board = create_board()
    for offset in range(5):
        board = place_stone(board, 4 + offset, 4 + offset, "black")

    assert check_winner(board) == "black"


def test_detect_anti_diagonal_win():
    board = create_board()
    for offset in range(5):
        board = place_stone(board, 8 - offset, 4 + offset, "white")

    assert check_winner(board) == "white"


def test_four_in_row_is_not_win():
    board = create_board()
    for col in range(4):
        board = place_stone(board, 0, col, "black")

    assert check_winner(board) is None


def test_five_at_board_edge_is_win():
    board = create_board()
    for row in range(10, 15):
        board = place_stone(board, row, 14, "black")

    assert check_winner(board) == "black"


def test_no_false_positive_across_gaps():
    board = create_board()
    for col in [0, 1, 2, 4, 5]:
        board = place_stone(board, 7, col, "black")

    assert check_winner(board) is None
