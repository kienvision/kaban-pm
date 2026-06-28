from fastapi import APIRouter, Depends

from app import db
from app.auth import require_user
from app.models import BoardData

router = APIRouter(prefix="/api")


@router.get("/board", response_model=BoardData)
def read_board(user: str = Depends(require_user)) -> BoardData:
    return db.get_board(user)


@router.put("/board", response_model=BoardData)
def write_board(board: BoardData, user: str = Depends(require_user)) -> BoardData:
    db.save_board(user, board)
    return board
