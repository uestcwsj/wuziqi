from dataclasses import dataclass
from random import choice
from typing import List, Optional

from backend.app.game import BOARD_SIZE, BLACK, EMPTY, WHITE, Board, check_winner, place_stone, validate_board
from backend.app.patterns import classify_move, score_move as pattern_score


@dataclass(frozen=True)
class Move:
    row: int
    col: int


VALID_DIFFICULTIES = {"easy", "medium", "hard"}


def validate_piece_pair(computer_piece: str, player_piece: str) -> None:
    valid = {BLACK, WHITE}
    if computer_piece not in valid or player_piece not in valid:
        raise ValueError("invalid piece pair")
    if computer_piece == player_piece:
        raise ValueError("invalid piece pair")


def candidate_moves(board: Board, radius: int = 2) -> List[Move]:
    validate_board(board)
    occupied = [(r, c) for r in range(BOARD_SIZE) for c in range(BOARD_SIZE) if board[r][c] != EMPTY]
    if not occupied:
        return [Move(BOARD_SIZE // 2, BOARD_SIZE // 2)]
    candidates = set()
    for row, col in occupied:
        for dr in range(-radius, radius + 1):
            for dc in range(-radius, radius + 1):
                nr, nc = row + dr, col + dc
                if 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE and board[nr][nc] == EMPTY:
                    candidates.add((nr, nc))
    if not candidates:
        return [Move(r, c) for r in range(BOARD_SIZE) for c in range(BOARD_SIZE) if board[r][c] == EMPTY]
    return [Move(r, c) for r, c in candidates]


def choose_move(board: Board, difficulty: str, computer_piece: str, player_piece: str) -> Move:
    validate_piece_pair(computer_piece, player_piece)
    validate_board(board)
    candidates = candidate_moves(board)
    if not candidates:
        raise ValueError("board is full")
    if difficulty == "easy":
        return _choose_easy(board, candidates, computer_piece, player_piece)
    if difficulty == "medium":
        return _choose_medium(board, candidates, computer_piece, player_piece)
    if difficulty == "hard":
        return _choose_hard(board, candidates, computer_piece, player_piece)
    raise ValueError("invalid difficulty")


def _choose_easy(board: Board, candidates: List[Move], computer_piece: str, player_piece: str) -> Move:
    # Must take immediate win
    win_move = _find_immediate_win(board, candidates, computer_piece)
    if win_move:
        return win_move
    # Block opponent win with high probability
    block_move = _find_immediate_win(board, candidates, player_piece)
    if block_move:
        return block_move
    return choice(candidates)


def _choose_medium(board: Board, candidates: List[Move], computer_piece: str, player_piece: str) -> Move:
    # Must take immediate win
    win_move = _find_immediate_win(board, candidates, computer_piece)
    if win_move:
        return win_move
    # Must block opponent immediate win
    block_move = _find_immediate_win(board, candidates, player_piece)
    if block_move:
        return block_move

    # Score-based selection with defense weight
    return max(
        candidates,
        key=lambda m: (
            pattern_score(board, m.row, m.col, computer_piece) * 1.0
            + pattern_score(board, m.row, m.col, player_piece) * 1.15,
            -abs(m.row - BOARD_SIZE // 2) - abs(m.col - BOARD_SIZE // 2),
        ),
    )


def _choose_hard(board: Board, candidates: List[Move], computer_piece: str, player_piece: str) -> Move:
    # First check immediate win and block (forced moves)
    win_move = _find_immediate_win(board, candidates, computer_piece)
    if win_move:
        return win_move
    block_move = _find_immediate_win(board, candidates, player_piece)
    if block_move:
        return block_move

    # Score-based selection as baseline (same as medium)
    from backend.app.patterns import score_move
    from backend.app.search import search_best_move

    sorted_candidates = sorted(
        candidates,
        key=lambda m: (
            score_move(board, m.row, m.col, computer_piece) * 1.0
            + score_move(board, m.row, m.col, player_piece) * 1.15,
            -abs(m.row - BOARD_SIZE // 2) - abs(m.col - BOARD_SIZE // 2),
        ),
        reverse=True,
    )

    top_score = score_move(board, sorted_candidates[0].row, sorted_candidates[0].col, computer_piece)
    # If the top move would create a very strong pattern (open four or better), take it directly
    if top_score >= 100_000:
        return sorted_candidates[0]

    # Use negamax search for deeper evaluation on ambiguous positions
    try:
        search_result = search_best_move(board, computer_piece, player_piece, depth=2, time_limit_ms=800)
        search_result_score = score_move(board, search_result.row, search_result.col, computer_piece)
        # If search found a worse move than the scoring heuristic, prefer the heuristics
        if search_result_score < top_score:
            return sorted_candidates[0]
        return search_result
    except Exception:
        return sorted_candidates[0]


def _find_immediate_win(board: Board, candidates: List[Move], piece: str) -> Optional[Move]:
    for move in candidates:
        if _creates_win(board, move, piece):
            return move
    return None


def _creates_win(board: Board, move: Move, piece: str) -> bool:
    return check_winner(place_stone(board, move.row, move.col, piece)) == piece
