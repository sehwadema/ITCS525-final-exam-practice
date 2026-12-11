from datetime import datetime, timezone, timedelta
from sqlmodel import Session, select

from app.models import CalculationSession, CalculatorLog


SESSION_GAP = timedelta(seconds=10)


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def save_calculation(
    db: Session,
    expr: str,
    result: int | float
):
    now = utc_now()

    latest = db.exec(
        select(CalculatorLog)
        .order_by(
            CalculatorLog.timestamp.desc(),
            CalculatorLog.id.desc()
        )
        .limit(1)
    ).first()

    if latest is None:
        calculation_session = CalculationSession(
            started_at=now
        )

    elif now - latest.timestamp <= SESSION_GAP:
        calculation_session = latest.session

    else:
        calculation_session = CalculationSession(
            started_at=now
        )

        latest.session.ended_at = latest.timestamp

    log = CalculatorLog(
        expression=expr,
        result=result,
        timestamp=now,
        session=calculation_session
    )

    db.add(log)
    db.commit()
    db.refresh(log)

    return log