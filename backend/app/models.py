from typing import List, Literal, Optional

from pydantic import BaseModel, Field

Difficulty = Literal["easy", "medium", "hard"]


class NewGameRequest(BaseModel):
    difficulty: Difficulty = "medium"


class MoveModel(BaseModel):
    row: int = Field(ge=0, le=14)
    col: int = Field(ge=0, le=14)


class PlayerMoveRequest(BaseModel):
    board: List[List[str]]
    row: int
    col: int
    difficulty: Difficulty = "medium"


class NewGameResponse(BaseModel):
    board: List[List[str]]
    current_turn: Literal["black", "white"]
    winner: Optional[str]
    is_draw: bool
    message: str


class PlayerMoveResponse(BaseModel):
    board: List[List[str]]
    player_move: MoveModel
    computer_move: Optional[MoveModel]
    winner: Optional[str]
    is_draw: bool
    message: str
