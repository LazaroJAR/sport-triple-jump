"""Esquema triple_jump: eventos, categorías, reglamento, tipología de resultado, saltadores, competencias de salto triple, intentos e indicadores biomecánicos."""

import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.db.base import Base

SCHEMA = "triple_jump"

# Las distancias de salto se almacenan en centímetros enteros; el tiempo de contacto, en milisegundos enteros.
# Las magnitudes biomecánicas conservan las unidades del documento de indicadores (m, m/s, grados).


class SuiteEvent(Base):
    __tablename__ = "suite_events"
    __table_args__ = (
        UniqueConstraint("code", name="uq_triple_jump_suite_events_code"),
        {"schema": SCHEMA},
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    code: Mapped[str] = mapped_column(String(64), nullable=False)
    country_code: Mapped[str] = mapped_column(String(3), nullable=False, default="CUB")
    city: Mapped[str | None] = mapped_column(String(120), nullable=True)
    starts_on: Mapped[date] = mapped_column(Date, nullable=False)
    ends_on: Mapped[date | None] = mapped_column(Date, nullable=True)
    scope: Mapped[str] = mapped_column(String(24), nullable=False, default="national")
    event_kind: Mapped[str] = mapped_column(String(32), nullable=False, default="championship")
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class Category(Base):
    """Categoría de competencia: sexo y grupo de edad."""

    __tablename__ = "categories"
    __table_args__ = (
        UniqueConstraint("code", name="uq_triple_jump_categories_code"),
        {"schema": SCHEMA},
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code: Mapped[str] = mapped_column(String(32), nullable=False)
    label: Mapped[str] = mapped_column(String(120), nullable=False)
    sex: Mapped[str | None] = mapped_column(String(12), nullable=True)
    age_group: Mapped[str | None] = mapped_column(String(24), nullable=True)  # junior | sub23 | senior | master
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)


class Regulation(Base):
    """Reglamento World Athletics (intentos por ronda y total de intentos de un finalista)."""

    __tablename__ = "regulations"
    __table_args__ = (
        UniqueConstraint("code", name="uq_triple_jump_regulations_code"),
        {"schema": SCHEMA},
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code: Mapped[str] = mapped_column(String(32), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    style: Mapped[str] = mapped_column(String(24), nullable=False, default="wa")
    attempts_per_round: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    max_attempts: Mapped[int] = mapped_column(Integer, nullable=False, default=6)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class ResultType(Base):
    """Tipología de resultado especial: NM (sin marca: todos nulos), DNS (no salió), DNF (se retiró), DQ (descalificado), etc."""

    __tablename__ = "result_types"
    __table_args__ = (
        UniqueConstraint("code", name="uq_triple_jump_result_types_code"),
        {"schema": SCHEMA},
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code: Mapped[str] = mapped_column(String(16), nullable=False)
    label: Mapped[str] = mapped_column(String(160), nullable=False)
    category: Mapped[str] = mapped_column(String(24), nullable=False)


class Jumper(Base):
    """Saltador de triple. Talla y longitud de pierna son valores base; cada competencia guarda su propia medición.

    `pb_distance_cm` es la marca personal vigente (se mantiene sola, solo con viento legal); `pb_distance_base_cm` es la
    marca histórica registrada a mano, que nunca se borra. PB vigente = máximo entre la base y la mejor marca legal
    en competencias finalizadas.
    """

    __tablename__ = "jumpers"
    __table_args__ = {"schema": SCHEMA}

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    athlete_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("deportistas.athletes.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    nickname: Mapped[str | None] = mapped_column(String(80), nullable=True)
    category_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.categories.id", ondelete="SET NULL"),
        nullable=True,
    )
    height_m: Mapped[Decimal | None] = mapped_column(Numeric(3, 2), nullable=True)
    leg_length_m: Mapped[Decimal | None] = mapped_column(Numeric(3, 2), nullable=True)
    pb_distance_cm: Mapped[int | None] = mapped_column(Integer, nullable=True)
    pb_distance_base_cm: Mapped[int | None] = mapped_column(Integer, nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    category: Mapped["Category | None"] = relationship()


class Competition(Base):
    """Competencia de salto triple (clasificatoria o final): cada saltador tiene hasta 6 intentos."""

    __tablename__ = "competitions"
    __table_args__ = (
        Index("ix_triple_jump_competitions_event", "suite_event_id"),
        {"schema": SCHEMA},
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    suite_event_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.suite_events.id", ondelete="SET NULL"),
        nullable=True,
    )
    regulation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.regulations.id", ondelete="RESTRICT"),
        nullable=False,
    )
    category_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.categories.id", ondelete="RESTRICT"),
        nullable=False,
    )
    stage: Mapped[str] = mapped_column(String(16), nullable=False, default="final")  # qualification | final
    scheduled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    capture_mode: Mapped[str] = mapped_column(String(16), nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="draft")
    temperature_c: Mapped[Decimal | None] = mapped_column(Numeric(4, 1), nullable=True)
    video_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    category: Mapped["Category"] = relationship()


class CompetitionEntry(Base):
    """Participación de un saltador: orden de salida, mediciones del día y resultado (derivado de sus intentos)."""

    __tablename__ = "competition_entries"
    __table_args__ = (
        UniqueConstraint("competition_id", "jumper_id", name="uq_triple_jump_entries_competition_jumper"),
        UniqueConstraint("competition_id", "start_order", name="uq_triple_jump_entries_competition_order"),
        CheckConstraint("start_order BETWEEN 1 AND 99", name="ck_triple_jump_entries_order"),
        CheckConstraint("best_distance_cm IS NULL OR best_distance_cm > 0", name="ck_triple_jump_entries_best"),
        Index("ix_triple_jump_entries_jumper", "jumper_id"),
        {"schema": SCHEMA},
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    competition_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.competitions.id", ondelete="CASCADE"),
        nullable=False,
    )
    jumper_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.jumpers.id", ondelete="RESTRICT"),
        nullable=False,
    )
    start_order: Mapped[int] = mapped_column(Integer, nullable=False)
    bib_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="registered")  # registered | finished | nm | dns | dnf | dq
    result_type_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.result_types.id", ondelete="SET NULL"),
        nullable=True,
    )

    # Mediciones del día de la competencia
    height_m: Mapped[Decimal | None] = mapped_column(Numeric(3, 2), nullable=True)  # talla
    leg_length_m: Mapped[Decimal | None] = mapped_column(Numeric(3, 2), nullable=True)
    body_weight_kg: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)

    # Resultado (se recalcula solo a partir de los intentos)
    best_distance_cm: Mapped[int | None] = mapped_column(Integer, nullable=True)  # mejor salto válido (DSO)
    best_attempt_no: Mapped[int | None] = mapped_column(Integer, nullable=True)
    best_wind_ms: Mapped[Decimal | None] = mapped_column(Numeric(4, 1), nullable=True)  # viento del mejor salto
    position: Mapped[int | None] = mapped_column(Integer, nullable=True)
    gap_to_first_cm: Mapped[int | None] = mapped_column(Integer, nullable=True)
    qualified: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    jumper: Mapped["Jumper"] = relationship()


class JumpAttempt(Base):
    """Intento de salto triple (1–6): resultado (válido / nulo), distancia oficial, viento e indicadores medidos de la aproximación y de las fases brinco, paso y salto.

    Todos los indicadores biomecánicos son opcionales e independientes: se carga lo que haya disponible.
    Solo cuentan para el resultado los intentos `valid` con distancia.
    """

    __tablename__ = "jump_attempts"
    __table_args__ = (
        UniqueConstraint("entry_id", "attempt_no", name="uq_triple_jump_attempts_entry_attempt"),
        CheckConstraint("attempt_no BETWEEN 1 AND 6", name="ck_triple_jump_attempts_no"),
        CheckConstraint("outcome IN ('valid', 'foul')", name="ck_triple_jump_attempts_outcome"),
        CheckConstraint("distance_cm IS NULL OR distance_cm > 0", name="ck_triple_jump_attempts_distance"),
        Index("ix_triple_jump_attempts_entry", "entry_id"),
        {"schema": SCHEMA},
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    entry_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.competition_entries.id", ondelete="CASCADE"),
        nullable=False,
    )
    attempt_no: Mapped[int] = mapped_column(Integer, nullable=False)
    outcome: Mapped[str] = mapped_column(String(8), nullable=False)  # valid | foul

    # Distancias
    distance_cm: Mapped[int | None] = mapped_column(Integer, nullable=True)  # distancia del salto oficial (DSO)
    foot_to_board_m: Mapped[Decimal | None] = mapped_column(Numeric(4, 2), nullable=True)  # pie → zona de despegue (dPdes)
    wind_ms: Mapped[Decimal | None] = mapped_column(Numeric(4, 1), nullable=True)  # + a favor, − en contra

    # Longitud de pasos antes del despegue (S-3 … S-1)
    s_m3_m: Mapped[Decimal | None] = mapped_column(Numeric(4, 2), nullable=True)
    s_m2_m: Mapped[Decimal | None] = mapped_column(Numeric(4, 2), nullable=True)
    s_m1_m: Mapped[Decimal | None] = mapped_column(Numeric(4, 2), nullable=True)

    # Velocidad resultante de los pasos antes del despegue (V-3 … V-1)
    v_m3_ms: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    v_m2_ms: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    v_m1_ms: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)

    # Brinco (B)
    hop_contact_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)  # tcB
    hop_flight_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)  # tvB
    hop_horizontal_ms: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)  # vHB
    hop_vertical_ms: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)  # vVB
    hop_distance_m: Mapped[Decimal | None] = mapped_column(Numeric(4, 2), nullable=True)  # dB
    hop_angle_deg: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)  # αB

    # Paso (P)
    step_contact_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)  # tcP
    step_flight_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)  # tvP
    step_horizontal_ms: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)  # vHP
    step_vertical_ms: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)  # vVP
    step_distance_m: Mapped[Decimal | None] = mapped_column(Numeric(4, 2), nullable=True)  # dP
    step_angle_deg: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)  # αP

    # Salto (S)
    jump_contact_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)  # tcS
    jump_flight_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)  # tvS
    jump_horizontal_ms: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)  # vHS
    jump_vertical_ms: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)  # vVS
    jump_distance_m: Mapped[Decimal | None] = mapped_column(Numeric(4, 2), nullable=True)  # dS
    jump_angle_deg: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)  # αS

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class AttemptMetrics(Base):
    """Indicadores derivados de un intento. Cada uno se calcula solo si están todos sus datos; si no, queda nulo."""

    __tablename__ = "attempt_metrics"
    __table_args__ = (
        UniqueConstraint("attempt_id", name="uq_triple_jump_attempt_metrics_attempt"),
        {"schema": SCHEMA},
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    attempt_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey(f"{SCHEMA}.jump_attempts.id", ondelete="CASCADE"),
        nullable=False,
    )
    effective_distance_m: Mapped[Decimal | None] = mapped_column(Numeric(6, 3), nullable=True)  # DEff = DSO + dPdes
    mean_step_length_m: Mapped[Decimal | None] = mapped_column(Numeric(5, 3), nullable=True)  # media de S-3…S-1
    step_progression_m: Mapped[Decimal | None] = mapped_column(Numeric(5, 3), nullable=True)  # S-1 − S-3
    v_approach_max_ms: Mapped[Decimal | None] = mapped_column(Numeric(6, 3), nullable=True)  # máx. de V-3…V-1
    approach_speed_gain_ms: Mapped[Decimal | None] = mapped_column(Numeric(6, 3), nullable=True)  # V-1 − V-3
    hop_v_res_ms: Mapped[Decimal | None] = mapped_column(Numeric(6, 3), nullable=True)  # vRB = √(vH² + vV²)
    hop_speed_loss_ms: Mapped[Decimal | None] = mapped_column(Numeric(6, 3), nullable=True)  # Pv RB
    hop_speed_loss_pct: Mapped[Decimal | None] = mapped_column(Numeric(6, 2), nullable=True)  # PRvRB
    hop_rel_distance_pct: Mapped[Decimal | None] = mapped_column(Numeric(6, 2), nullable=True)  # DrB = dB / DEff × 100
    step_v_res_ms: Mapped[Decimal | None] = mapped_column(Numeric(6, 3), nullable=True)  # vRP = √(vH² + vV²)
    step_speed_loss_ms: Mapped[Decimal | None] = mapped_column(Numeric(6, 3), nullable=True)  # Pv RP
    step_speed_loss_pct: Mapped[Decimal | None] = mapped_column(Numeric(6, 2), nullable=True)  # PRvRP
    step_rel_distance_pct: Mapped[Decimal | None] = mapped_column(Numeric(6, 2), nullable=True)  # DrP = dP / DEff × 100
    jump_v_res_ms: Mapped[Decimal | None] = mapped_column(Numeric(6, 3), nullable=True)  # vRS = √(vH² + vV²)
    jump_speed_loss_ms: Mapped[Decimal | None] = mapped_column(Numeric(6, 3), nullable=True)  # Pv RS
    jump_speed_loss_pct: Mapped[Decimal | None] = mapped_column(Numeric(6, 2), nullable=True)  # PRvRS
    jump_rel_distance_pct: Mapped[Decimal | None] = mapped_column(Numeric(6, 2), nullable=True)  # DrS = dS / DEff × 100
    computed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
