import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from app.config import settings


def _connect() -> sqlite3.Connection:
    Path(settings.history_db).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(settings.history_db)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS researches (
                id TEXT PRIMARY KEY,
                topic TEXT NOT NULL,
                report TEXT NOT NULL,
                plan TEXT,
                sources TEXT,
                critique TEXT,
                iterations INTEGER,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def save_research(
    research_id: str,
    topic: str,
    report: str,
    plan: list | None = None,
    sources: list | None = None,
    critique: str | None = None,
    iterations: int = 0,
) -> dict:
    created_at = datetime.now(timezone.utc).isoformat()
    with _connect() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO researches
            (id, topic, report, plan, sources, critique, iterations, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                research_id,
                topic,
                report,
                json.dumps(plan or [], ensure_ascii=False),
                json.dumps(sources or [], ensure_ascii=False),
                critique or "",
                iterations,
                created_at,
            ),
        )
        conn.commit()
    return {"id": research_id, "created_at": created_at}


def list_researches(limit: int = 50) -> list[dict]:
    with _connect() as conn:
        rows = conn.execute(
            """
            SELECT id, topic, iterations, created_at,
                   LENGTH(report) as report_chars
            FROM researches
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [
        {
            "id": r["id"],
            "topic": r["topic"],
            "iterations": r["iterations"],
            "created_at": r["created_at"],
            "report_chars": r["report_chars"],
        }
        for r in rows
    ]


def get_research(research_id: str) -> dict | None:
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM researches WHERE id = ?", (research_id,)
        ).fetchone()
    if not row:
        return None
    return {
        "id": row["id"],
        "topic": row["topic"],
        "report": row["report"],
        "plan": json.loads(row["plan"]) if row["plan"] else [],
        "sources": json.loads(row["sources"]) if row["sources"] else [],
        "critique": row["critique"] or "",
        "iterations": row["iterations"],
        "created_at": row["created_at"],
    }


def delete_research(research_id: str) -> bool:
    with _connect() as conn:
        cursor = conn.execute("DELETE FROM researches WHERE id = ?", (research_id,))
        conn.commit()
        return cursor.rowcount > 0