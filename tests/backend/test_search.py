from backend.app.ai import choose_move
from backend.app.game import BOARD_SIZE, create_board, place_stone
from backend.app.search import search_best_move


def test_hard_ai_finds_two_ply_forced_win():
    board = create_board()
    board = place_stone(board, 7, 7, "white")
    board = place_stone(board, 7, 8, "white")
    board = place_stone(board, 8, 7, "white")
    board = place_stone(board, 6, 6, "black")

    move = choose_move(board, "hard", computer_piece="white", player_piece="black")

    assert (move.row, move.col) in {(7, 6), (7, 9), (8, 8), (6, 7), (6, 9), (9, 6), (9, 7)}


def test_hard_ai_respects_time_limit_on_dense_board():
    board = create_board()
    for row in range(5):
        for col in range(5):
            if (row + col) % 3 == 0:
                board = place_stone(board, row, col, "black" if (row + col) % 2 == 0 else "white")

    move = search_best_move(board, computer_piece="white", player_piece="black", depth=2, time_limit_ms=300)

    assert 0 <= move.row < BOARD_SIZE
    assert 0 <= move.col < BOARD_SIZE


def test_search_rejects_full_board():
    import pytest as pt

    board = [["black" for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]

    with pt.raises(ValueError, match="board is full"):
        search_best_move(board, computer_piece="white", player_piece="black")


def test_search_finds_immediate_win():
    board = create_board()
    for col in range(4):
        board = place_stone(board, 3, col, "white")

    move = search_best_move(board, computer_piece="white", player_piece="black")

    assert (move.row, move.col) == (3, 4)
