import time
from typing import List, Optional

from backend.app.ai import Move, candidate_moves, validate_piece_pair
from backend.app.game import BOARD_SIZE, BLACK, EMPTY, WHITE, Board, check_winner, create_board, place_stone, validate_board
from backend.app.patterns import classify_move, score_move as pattern_score


def evaluate_board(board: Board, computer_piece: str, player_piece: str) -> int:
    candidates = candidate_moves(board)
    if not candidates:
        return 0
    comp_score = sum(pattern_score(board, m.row, m.col, computer_piece) for m in candidates[:50])
    play_score = sum(pattern_score(board, m.row, m.col, player_piece) for m in candidates[:50])
    return comp_score - int(play_score * 1.15)


def ordered_candidates(board: Board, computer_piece: str, player_piece: str) -> List[Move]:
    candidates = candidate_moves(board)
    if not candidates:
        return []

    # Sort by combined score descending for better pruning
    return sorted(
        candidates,
        key=lambda m: pattern_score(board, m.row, m.col, computer_piece)
        + pattern_score(board, m.row, m.col, player_piece),
        reverse=True,
    )


def search_best_move(
    board: Board,
    computer_piece: str,
    player_piece: str,
    depth: int = 2,
    time_limit_ms: int = 800,
) -> Move:
    validate_piece_pair(computer_piece, player_piece)
    validate_board(board)

    candidates = ordered_candidates(board, computer_piece, player_piece)
    if not candidates:
        raise ValueError("board is full")

    # Limit candidates for speed
    search_candidates = candidates[:30]

    started_at = time.monotonic()
    best_move = search_candidates[0]
    best_score = -10_000_000

    for move in search_candidates:
        if time.monotonic() - started_at > time_limit_ms / 1000:
            break

        new_board = place_stone(board, move.row, move.col, computer_piece)
        if check_winner(new_board) == computer_piece:
            return move

        score = -negamax(
            new_board,
            depth - 1,
            -10_000_000,
            10_000_000,
            player_piece,
            computer_piece,
            started_at,
            time_limit_ms / 1000,
        )

        if score > best_score:
            best_score = score
            best_move = move

    return best_move


def negamax(
    board: Board,
    depth: int,
    alpha: int,
    beta: int,
    current_piece: str,
    other_piece: str,
    started_at: float,
    time_limit: float,
) -> int:
    winner = check_winner(board)
    if winner == current_piece:
        return 1_000_000 + depth
    if winner == other_piece:
        return -(1_000_000 + depth)

    if depth == 0:
        return evaluate_board(board, current_piece, other_piece)

    if time.monotonic() - started_at > time_limit:
        return evaluate_board(board, current_piece, other_piece)

    candidates = ordered_candidates(board, current_piece, other_piece)
    if not candidates:
        return 0

    search_candidates = candidates[:20]

    best = -10_000_000
    for move in search_candidates:
        new_board = place_stone(board, move.row, move.col, current_piece)
        score = -negamax(
            new_board,
            depth - 1,
            -beta,
            -alpha,
            other_piece,
            current_piece,
            started_at,
            time_limit,
        )
        if score > best:
            best = score
        if score > alpha:
            alpha = score
        if alpha >= beta:
            break

    return best
