import math
from collections import deque
from datetime import datetime
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from asteval import Interpreter

from models import Expression, CalculatorLog

HISTORY_MAX = 1000

# HISTORY (in-memory for now)
history = deque(maxlen=HISTORY_MAX)

app = FastAPI(title="Mini Calculator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Safe evaluator
aeval = Interpreter(
    minimal=True,
    usersyms={"pi": math.pi, "e": math.e}
)


@app.post("/calculate")
def calculate(expression: Expression):
    expr = expression.expr

    try:
        code = expression.expand_percent()
        result = aeval(code)

        if aeval.error:
            msg = "; ".join(str(e.get_error()) for e in aeval.error)
            aeval.error.clear()
            return {"ok": False, "expr": expr, "result": "", "error": msg}

        history.append({
            "expr": expr,
            "result": result,
            "timestamp": datetime.now().isoformat(),
        })

        return {"ok": True, "expr": expr, "result": result, "error": ""}

    except Exception as e:
        return {"ok": False, "expr": expr, "error": str(e)}


@app.get("/history")
def get_history(limit: int = 50) -> list[CalculatorLog]:
    return list(history)[:limit]


@app.delete("/history")
def clear_history():
    history.clear()
    return {"ok": True}
