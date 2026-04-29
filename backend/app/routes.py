from fastapi import APIRouter, HTTPException

from backend.app.ai import choose_move
from backend.app.game import BLACK, WHITE, check_winner, create_board, is_draw, place_stone, validate_player_turn_state
from backend.app.models import (
    MoveModel,
    NewGameRequest,
    NewGameResponse,
    PlayerMoveRequest,
    PlayerMoveResponse,
)

router = APIRouter(prefix="/api")


@router.post("/new-game", response_model=NewGameResponse)
def new_game(_: NewGameRequest) -> NewGameResponse:
    return NewGameResponse(
        board=create_board(),
        current_turn=BLACK,
        winner=None,
        is_draw=False,
        message="new game started",
    )


@router.post("/player-move", response_model=PlayerMoveResponse)
def player_move(request: PlayerMoveRequest) -> PlayerMoveResponse:
    try:
        validate_player_turn_state(request.board)
        board = place_stone(request.board, request.row, request.col, BLACK)
        winner = check_winner(board)
        if winner or is_draw(board):
            return PlayerMoveResponse(
                board=board,
                player_move=MoveModel(row=request.row, col=request.col),
                computer_move=None,
                winner=winner,
                is_draw=is_draw(board),
                message="game ended",
            )

        computer_move = choose_move(board, request.difficulty, computer_piece=WHITE, player_piece=BLACK)
        board = place_stone(board, computer_move.row, computer_move.col, WHITE)
        winner = check_winner(board)
        return PlayerMoveResponse(
            board=board,
            player_move=MoveModel(row=request.row, col=request.col),
            computer_move=MoveModel(row=computer_move.row, col=computer_move.col),
            winner=winner,
            is_draw=is_draw(board),
            message="computer moved",
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
