import json
import sqlite3
from pathlib import Path

from app.models.schemas import ReadinessDecision

DEFAULT_DB_PATH = Path("audit_ledger.db")


class AuditLedger:
    """Append-only SQLite ledger storing every readiness decision and SHA-256 hash."""

    def __init__(self, db_path: Path = DEFAULT_DB_PATH) -> None:
        self.db_path = db_path
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS audit_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    athlete_id TEXT NOT NULL,
                    status TEXT NOT NULL,
                    readiness_score REAL,
                    triggered_rules TEXT NOT NULL,
                    audit_hash TEXT NOT NULL,
                    evaluated_at TEXT NOT NULL
                )
                """
            )

    def record_decision(self, decision: ReadinessDecision) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO audit_logs (
                    athlete_id, status, readiness_score,
                    triggered_rules, audit_hash, evaluated_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    decision.athlete_id,
                    decision.status,
                    decision.readiness_score,
                    json.dumps(decision.triggered_rules),
                    decision.audit_hash,
                    decision.evaluated_at.isoformat(),
                ),
            )

    def list_decisions(self, limit: int = 50) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT athlete_id, status, readiness_score,
                       triggered_rules, audit_hash, evaluated_at
                FROM audit_logs
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [
            {
                "athlete_id": row["athlete_id"],
                "status": row["status"],
                "readiness_score": row["readiness_score"],
                "triggered_rules": json.loads(row["triggered_rules"]),
                "audit_hash": row["audit_hash"],
                "evaluated_at": row["evaluated_at"],
            }
            for row in rows
        ]