from datetime import datetime
from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Column
from sqlalchemy.dialects.mysql import DATETIME, DOUBLE


class CalculationSession(SQLModel, table=True):
    id: int | None = Field(
        default=None, primary_key=True
    )

    started_at: datetime = Field(
        sa_column=Column(DATETIME(fsp=6), nullable=False)
    )

    ended_at: datetime | None = Field(
        default=None,
        sa_column=Column(DATETIME(fsp=6), nullable=True)
    )

    logs: list["CalculatorLog"] = Relationship(
        back_populates="session",
        cascade_delete=True
    )


class CalculatorLog(SQLModel, table=True):
    id: int | None = Field(
        default=None, primary_key=True
    )

    expression: str

    result: float = Field(
        sa_column=Column(DOUBLE, nullable=False)
    )

    timestamp: datetime = Field(
        sa_column=Column(DATETIME(fsp=6), nullable=False)
    )

    session_id: int = Field(
        foreign_key="calculationsession.id",
        nullable=False
    )

    session: CalculationSession = Relationship(
        back_populates="logs"
    )