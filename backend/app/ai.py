from dataclasses import dataclass
from random import choice
from typing import List, Optional

from backend.app.game import BOARD_SIZE, EMPTY, Board, check_winner, place_stone, validate_board


@dataclass(frozen=True)
class Move:
    row: int
    col: int


def choose_move(board: Board, difficulty: str, computer_piece: str, player_piece: str) -> Move:
    validate_board(board)
    empty_cells = _empty_cells(board)
    if not empty_cells:
        raise ValueError("board is full")
    if difficulty == "easy":
        return _choose_easy(empty_cells)
    if difficulty == "medium":
        return _choose_medium(board, empty_cells, computer_piece, player_piece)
    if difficulty == "hard":
        return _choose_hard(board, empty_cells, computer_piece, player_piece)
    raise ValueError("invalid difficulty")


def _empty_cells(board: Board) -> List[Move]:
    return [Move(row, col) for row in range(BOARD_SIZE) for col in range(BOARD_SIZE) if board[row][col] == EMPTY]


def _choose_easy(empty_cells: List[Move]) -> Move:
    return choice(empty_cells)


def _choose_medium(board: Board, empty_cells: List[Move], computer_piece: str, player_piece: str) -> Move:
    winning_move = _find_immediate_win(board, empty_cells, computer_piece)
    if winning_move:
        return winning_move
    blocking_move = _find_immediate_win(board, empty_cells, player_piece)
    if blocking_move:
        return blocking_move
    center = Move(BOARD_SIZE // 2, BOARD_SIZE // 2)
    if board[center.row][center.col] == EMPTY:
        return center
    return min(empty_cells, key=lambda move: abs(move.row - center.row) + abs(move.col - center.col))


def _choose_hard(board: Board, empty_cells: List[Move], computer_piece: str, player_piece: str) -> Move:
    forced_move = _choose_medium(board, empty_cells, computer_piece, player_piece)
    if _creates_win(board, forced_move, computer_piece) or _creates_win(board, forced_move, player_piece):
        return forced_move

    candidates = _nearby_empty_cells(board, empty_cells)
    return max(
        candidates,
        key=lambda move: (
            _score_move(board, move, computer_piece) * 2 + _score_move(board, move, player_piece),
            -abs(move.row - BOARD_SIZE // 2) - abs(move.col - BOARD_SIZE // 2),
        ),
    )


def _find_immediate_win(board: Board, empty_cells: List[Move], piece: str) -> Optional[Move]:
    for move in empty_cells:
        if _creates_win(board, move, piece):
            return move
    return None


def _creates_win(board: Board, move: Move, piece: str) -> bool:
    return check_winner(place_stone(board, move.row, move.col, piece)) == piece


def _nearby_empty_cells(board: Board, empty_cells: List[Move]) -> List[Move]:
    occupied = [(row, col) for row in range(BOARD_SIZE) for col in range(BOARD_SIZE) if board[row][col] != EMPTY]
    if not occupied:
        return [Move(BOARD_SIZE // 2, BOARD_SIZE // 2)]
    nearby = []
    for move in empty_cells:
        if any(abs(move.row - row) <= 2 and abs(move.col - col) <= 2 for row, col in occupied):
            nearby.append(move)
    return nearby or empty_cells


def _score_move(board: Board, move: Move, piece: str) -> int:
    score = 0
    for delta_row, delta_col in [(0, 1), (1, 0), (1, 1), (1, -1)]:
        line_count = 1
        line_count += _count_direction(board, move, piece, delta_row, delta_col)
        line_count += _count_direction(board, move, piece, -delta_row, -delta_col)
        score = max(score, line_count * line_count)
    return score


def _count_direction(board: Board, move: Move, piece: str, delta_row: int, delta_col: int) -> int:
    count = 0
    row = move.row + delta_row
    col = move.col + delta_col
    while 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE and board[row][col] == piece:
        count += 1
        row += delta_row
        col += delta_col
    return count
