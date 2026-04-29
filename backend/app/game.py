from copy import deepcopy
from typing import List, Tuple

BOARD_SIZE = 15
EMPTY = ""
BLACK = "black"
WHITE = "white"
VALID_CELLS = {EMPTY, BLACK, WHITE}

Board = List[List[str]]


def create_board() -> Board:
    return [[EMPTY for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]


def validate_board(board: Board) -> None:
    if len(board) != BOARD_SIZE or any(len(row) != BOARD_SIZE for row in board):
        raise ValueError("board must be 15x15")
    for row in board:
        for cell in row:
            if cell not in VALID_CELLS:
                raise ValueError("invalid cell value")


def validate_position(row: int, col: int) -> None:
    if row < 0 or row >= BOARD_SIZE or col < 0 or col >= BOARD_SIZE:
        raise ValueError("position is out of bounds")


def place_stone(board: Board, row: int, col: int, piece: str) -> Board:
    validate_board(board)
    validate_position(row, col)
    if piece not in {BLACK, WHITE}:
        raise ValueError("invalid piece")
    if board[row][col] != EMPTY:
        raise ValueError("cell is already occupied")

    updated = deepcopy(board)
    updated[row][col] = piece
    return updated


def count_pieces(board: Board) -> Tuple[int, int]:
    black_count = sum(1 for row in board for cell in row if cell == BLACK)
    white_count = sum(1 for row in board for cell in row if cell == WHITE)
    return black_count, white_count


def validate_player_turn_state(board: Board) -> None:
    validate_board(board)
    if check_winner(board) is not None:
        raise ValueError("game is already over")
    black_count, white_count = count_pieces(board)
    if not (black_count == white_count or black_count == white_count + 1):
        raise ValueError("invalid piece counts")


def is_draw(board: Board) -> bool:
    validate_board(board)
    return check_winner(board) is None and all(cell != EMPTY for row in board for cell in row)


DIRECTIONS = [(0, 1), (1, 0), (1, 1), (1, -1)]


def check_winner(board: Board):
    validate_board(board)
    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            piece = board[row][col]
            if piece == EMPTY:
                continue
            for delta_row, delta_col in DIRECTIONS:
                if _has_five_from(board, row, col, delta_row, delta_col, piece):
                    return piece
    return None


def _has_five_from(board: Board, row: int, col: int, delta_row: int, delta_col: int, piece: str) -> bool:
    for step in range(5):
        next_row = row + delta_row * step
        next_col = col + delta_col * step
        if next_row < 0 or next_row >= BOARD_SIZE or next_col < 0 or next_col >= BOARD_SIZE:
            return False
        if board[next_row][next_col] != piece:
            return False
    return True
