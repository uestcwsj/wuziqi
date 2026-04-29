import pytest

from backend.app.ai import choose_move
from backend.app.game import BOARD_SIZE, create_board, place_stone


def test_easy_ai_returns_empty_cell():
    board = place_stone(create_board(), 7, 7, "black")

    move = choose_move(board, "easy", computer_piece="white", player_piece="black")

    assert board[move.row][move.col] == ""


def test_easy_ai_returns_last_empty_cell():
    board = [["black" for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
    board[14][14] = ""

    move = choose_move(board, "easy", computer_piece="white", player_piece="black")

    assert (move.row, move.col) == (14, 14)


def test_ai_raises_when_board_full():
    board = [["black" for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]

    with pytest.raises(ValueError, match="board is full"):
        choose_move(board, "easy", computer_piece="white", player_piece="black")


def test_medium_ai_uses_center_on_empty_board():
    move = choose_move(create_board(), "medium", computer_piece="white", player_piece="black")

    assert (move.row, move.col) == (7, 7)


def test_medium_ai_takes_winning_move():
    board = create_board()
    for col in range(4):
        board = place_stone(board, 7, col, "white")

    move = choose_move(board, "medium", computer_piece="white", player_piece="black")

    assert (move.row, move.col) == (7, 4)


def test_medium_ai_blocks_open_four():
    board = create_board()
    for col in range(4):
        board = place_stone(board, 8, col, "black")

    move = choose_move(board, "medium", computer_piece="white", player_piece="black")

    assert (move.row, move.col) == (8, 4)


def test_medium_ai_rejects_invalid_difficulty_input():
    with pytest.raises(ValueError, match="invalid difficulty"):
        choose_move(create_board(), "expert", computer_piece="white", player_piece="black")


def test_hard_ai_prefers_stronger_threat():
    board = create_board()
    board = place_stone(board, 7, 7, "white")
    board = place_stone(board, 7, 8, "white")
    board = place_stone(board, 7, 9, "white")
    board = place_stone(board, 3, 3, "black")

    move = choose_move(board, "hard", computer_piece="white", player_piece="black")

    assert (move.row, move.col) in {(7, 6), (7, 10)}


def test_hard_ai_handles_edge_candidates():
    board = place_stone(create_board(), 0, 0, "black")

    move = choose_move(board, "hard", computer_piece="white", player_piece="black")

    assert 0 <= move.row < BOARD_SIZE
    assert 0 <= move.col < BOARD_SIZE
    assert board[move.row][move.col] == ""


def test_hard_ai_blocks_immediate_loss_before_extending_attack():
    board = create_board()
    for col in range(4):
        board = place_stone(board, 5, col, "black")
    board = place_stone(board, 10, 10, "white")
    board = place_stone(board, 10, 11, "white")

    move = choose_move(board, "hard", computer_piece="white", player_piece="black")

    assert (move.row, move.col) == (5, 4)


def test_hard_ai_rejects_malformed_board():
    with pytest.raises(ValueError, match="board must be 15x15"):
        choose_move([[""]], "hard", computer_piece="white", player_piece="black")


def test_easy_ai_takes_immediate_win():
    board = create_board()
    for col in range(4):
        board = place_stone(board, 7, col, "white")

    move = choose_move(board, "easy", computer_piece="white", player_piece="black")

    assert (move.row, move.col) == (7, 4)


def test_easy_ai_uses_nearby_candidate_on_sparse_board():
    board = place_stone(create_board(), 0, 0, "black")

    move = choose_move(board, "easy", computer_piece="white", player_piece="black")

    assert abs(move.row - 0) <= 2
    assert abs(move.col - 0) <= 2


def test_easy_ai_rejects_invalid_piece_pair():
    with pytest.raises(ValueError, match="invalid piece pair"):
        choose_move(create_board(), "easy", computer_piece="white", player_piece="white")


def test_medium_ai_prefers_open_four_over_open_three():
    board = create_board()
    board = place_stone(board, 7, 7, "white")
    board = place_stone(board, 7, 8, "white")
    board = place_stone(board, 9, 9, "black")

    move = choose_move(board, "medium", computer_piece="white", player_piece="black")

    assert (move.row, move.col) in {(7, 6), (7, 9)}
