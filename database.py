"""PostgreSQL persistence for tarot and five-elements readings."""

import os
from datetime import date, time

import psycopg
from psycopg.types.json import Jsonb


_schema_ready = False


def get_database_url() -> str:
    """Return the database URL provided locally or by the hosting platform."""
    return (
        os.getenv("DATABASE_URL")
        or os.getenv("POSTGRES_URL")
        or os.getenv("DATABASE_URL_UNPOOLED")
        or ""
    )


def is_database_configured() -> bool:
    return bool(get_database_url())


def _ensure_schema(connection: psycopg.Connection) -> None:
    global _schema_ready
    if _schema_ready:
        return

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS divination_records (
            id BIGSERIAL PRIMARY KEY,
            question TEXT NOT NULL,
            spread_type VARCHAR(32) NOT NULL,
            tone VARCHAR(16) NOT NULL DEFAULT 'balanced',
            cards JSONB NOT NULL,
            reading TEXT NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
        """
    )
    connection.execute(
        """
        ALTER TABLE divination_records
        ADD COLUMN IF NOT EXISTS tone VARCHAR(16) NOT NULL DEFAULT 'balanced'
        """
    )
    connection.execute(
        """
        CREATE INDEX IF NOT EXISTS divination_records_created_at_idx
        ON divination_records (created_at DESC)
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS wuxing_fortune_records (
            id BIGSERIAL PRIMARY KEY,
            birth_date DATE NOT NULL,
            birth_time TIME,
            time_unknown BOOLEAN NOT NULL,
            target_year SMALLINT NOT NULL,
            aspect VARCHAR(32) NOT NULL,
            tone VARCHAR(16) NOT NULL DEFAULT 'balanced',
            gender VARCHAR(16),
            birthplace VARCHAR(60),
            chart JSONB NOT NULL,
            reading TEXT NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
        """
    )
    connection.execute(
        """
        ALTER TABLE wuxing_fortune_records
        ADD COLUMN IF NOT EXISTS tone VARCHAR(16) NOT NULL DEFAULT 'balanced'
        """
    )
    connection.execute(
        """
        ALTER TABLE wuxing_fortune_records
        ADD COLUMN IF NOT EXISTS gender VARCHAR(16)
        """
    )
    connection.execute(
        """
        ALTER TABLE wuxing_fortune_records
        ADD COLUMN IF NOT EXISTS birthplace VARCHAR(60)
        """
    )
    connection.execute(
        """
        CREATE INDEX IF NOT EXISTS wuxing_fortune_records_created_at_idx
        ON wuxing_fortune_records (created_at DESC)
        """
    )
    _schema_ready = True


def save_divination(
    *,
    question: str,
    spread_type: str,
    tone: str,
    cards: list[dict],
    reading: str,
) -> int | None:
    """Save one successful reading and return its database id."""
    database_url = get_database_url()
    if not database_url:
        return None

    with psycopg.connect(database_url, connect_timeout=10) as connection:
        _ensure_schema(connection)
        record = connection.execute(
            """
            INSERT INTO divination_records (
                question, spread_type, tone, cards, reading
            )
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id
            """,
            (question, spread_type, tone, Jsonb(cards), reading),
        ).fetchone()

    return record[0] if record else None


def save_wuxing_fortune(
    *,
    birth_date: date,
    birth_time: time | None,
    time_unknown: bool,
    target_year: int,
    aspect: str,
    tone: str,
    gender: str,
    birthplace: str | None,
    chart: dict,
    reading: str,
) -> int | None:
    """Save one successful five-elements reading and return its database id."""
    database_url = get_database_url()
    if not database_url:
        return None

    with psycopg.connect(database_url, connect_timeout=10) as connection:
        _ensure_schema(connection)
        record = connection.execute(
            """
            INSERT INTO wuxing_fortune_records (
                birth_date,
                birth_time,
                time_unknown,
                target_year,
                aspect,
                tone,
                gender,
                birthplace,
                chart,
                reading
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            (
                birth_date,
                birth_time,
                time_unknown,
                target_year,
                aspect,
                tone,
                gender,
                birthplace,
                Jsonb(chart),
                reading,
            ),
        ).fetchone()

    return record[0] if record else None
