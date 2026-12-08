
from datetime import datetime, timezone
from collections import deque
from typing import Annotated

from fastapi import APIRouter, Depends
from asteval import Interpreter

from app.schemas import ExpressionIn
from app.dependencies import expand_percent, get_history

router = APIRouter()


@router.post("/calculate")
def calculate(
    expression: ExpressionIn,
    code: Annotated[str, Depends(expand_percent)],
    history: Annotated[deque, Depends(get_history)]
):
    expr = expression.expr

    try:
        evaluator = Interpreter()
        result = evaluator(code)

        if evaluator.error:
            raise ValueError(str(evaluator.error[0].get_error()))

        history.appendleft({
            "timestamp": datetime.now(timezone.utc),
            "expr": expr,
            "result": result
        })

        return {
            "ok": True,
            "expr": expr,
            "result": result,
            "error": ""
        }

    except Exception as e:
        return {
            "ok": False,
            "expr": expr,
            "result": None,
            "error": str(e)
        }
