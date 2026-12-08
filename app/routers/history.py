
from collections import deque
from typing import Annotated

from fastapi import APIRouter, Depends

from app.schemas import ExpressionOut
from app.dependencies import get_history

router = APIRouter()


@router.get("/history")
def read_history(
    history: Annotated[deque, Depends(get_history)],
    limit: int = 50
) -> list[ExpressionOut]:
    return list(history)[:limit]


@router.delete("/history")
def clear_history(
    history: Annotated[deque, Depends(get_history)]
):
    history.clear()
    return {"ok": True}
