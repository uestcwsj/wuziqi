from dataclasses import dataclass
from enum import IntEnum

from backend.app.game import BOARD_SIZE, BLACK, EMPTY, WHITE, Board, validate_position

DIRECTIONS = [(0, 1), (1, 0), (1, 1), (1, -1)]


class Pattern(IntEnum):
    FIVE = 6
    OPEN_FOUR = 5
    BLOCKED_FOUR = 4
    OPEN_THREE = 3
    BLOCKED_THREE = 2
    OPEN_TWO = 1
    OTHER = 0


PATTERN_SCORES = {
    Pattern.FIVE: 1_000_000,
    Pattern.OPEN_FOUR: 100_000,
    Pattern.BLOCKED_FOUR: 20_000,
    Pattern.OPEN_THREE: 5_000,
    Pattern.BLOCKED_THREE: 500,
    Pattern.OPEN_TWO: 100,
    Pattern.OTHER: 0,
}


@dataclass(frozen=True)
class PatternResult:
    best_pattern: Pattern
    open_ends: int
    max_run: int
    score: int


def classify_move(board: Board, row: int, col: int, piece: str) -> PatternResult:
    if piece not in {BLACK, WHITE}:
        raise ValueError("invalid piece")
    validate_position(row, col)

    best = Pattern.OTHER
    total_open_ends = 0
    max_run = 0

    for delta_row, delta_col in DIRECTIONS:
        run, open_ends = _count_run_and_ends(board, row, col, piece, delta_row, delta_col)
        max_run = max(max_run, run)
        total_open_ends += open_ends
        pattern = _classify_run(run, open_ends)
        if pattern > best:
            best = pattern

    return PatternResult(
        best_pattern=best,
        open_ends=total_open_ends,
        max_run=max_run,
        score=PATTERN_SCORES[best],
    )


def score_move(board: Board, row: int, col: int, piece: str) -> int:
    return classify_move(board, row, col, piece).score


def _count_run_and_ends(board: Board, row: int, col: int, piece: str, delta_row: int, delta_col: int):
    run = 1
    open_ends = 0

    # Count in positive direction
    r, c = row + delta_row, col + delta_col
    while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == piece:
        run += 1
        r += delta_row
        c += delta_col
    if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == EMPTY:
        open_ends += 1

    # Count in negative direction
    r, c = row - delta_row, col - delta_col
    while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == piece:
        run += 1
        r -= delta_row
        c -= delta_col
    if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and board[r][c] == EMPTY:
        open_ends += 1

    return run, open_ends


def _classify_run(run: int, open_ends: int) -> Pattern:
    if run >= 5:
        return Pattern.FIVE
    if run == 4:
        return Pattern.OPEN_FOUR if open_ends == 2 else Pattern.BLOCKED_FOUR if open_ends == 1 else Pattern.OTHER
    if run == 3:
        if open_ends == 2:
            return Pattern.OPEN_THREE
        if open_ends == 1:
            return Pattern.BLOCKED_THREE
        return Pattern.OTHER
    if run == 2:
        return Pattern.OPEN_TWO if open_ends == 2 else Pattern.OTHER
    return Pattern.OTHER
