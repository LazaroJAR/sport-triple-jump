# app/models/__init__.py de este servicio (módulo triple_jump):

from app.models.athlete_mirror import AthleteMirror
from app.models.triple_jump import (
    SuiteEvent,
    Category,
    Regulation,
    Jumper,
    Competition,
    CompetitionEntry,
    JumpAttempt,
    AttemptMetrics,
    ResultType,
)

__all__ = [
    "AthleteMirror",
    "SuiteEvent",
    "Category",
    "Regulation",
    "Jumper",
    "Competition",
    "CompetitionEntry",
    "JumpAttempt",
    "AttemptMetrics",
    "ResultType",
]

# main.py: crear el esquema junto al de deportistas
#     await conn.execute(text("CREATE SCHEMA IF NOT EXISTS deportistas"))
#     await conn.execute(text("CREATE SCHEMA IF NOT EXISTS triple_jump"))
# y ajustar título/descripcion/health: {"service": "sport-triple-jump", "sport": "triple_jump", "status": "ok"}
