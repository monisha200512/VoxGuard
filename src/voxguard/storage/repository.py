
import json
import sqlite3
from datetime import datetime, timezone
from contextlib import contextmanager

from src.voxguard.models.schemas import EvaluationResponse


class AuditRepository:

    def __init__(self, db_path="voxguard.db"):
        self.db_path = str(db_path)
        self._create_table()

    @contextmanager
    def _get_connection(self):
        """
        Opens a SQLite connection and guarantees that it is closed,
        even if a database operation raises an exception.
        """
        connection = sqlite3.connect(
            self.db_path,
            timeout=10,
        )

        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA synchronous=NORMAL")

        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def _create_table(self):
        with self._get_connection() as connection:
            connection.execute("PRAGMA journal_mode=WAL")
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS audit_records (
                    call_id TEXT PRIMARY KEY,
                    agent_id TEXT NOT NULL,
                    policy_version TEXT NOT NULL,
                    status TEXT NOT NULL,
                    risk_level TEXT NOT NULL,
                    human_review_required INTEGER NOT NULL,
                    violations_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )

    def save(self, agent_id: str, result: EvaluationResponse):
        violations_json = json.dumps(
            [
                violation.model_dump(mode="json")
                for violation in result.violations
            ]
        )

        created_at = datetime.now(timezone.utc).isoformat()

        try:
            with self._get_connection() as connection:
                connection.execute(
                    """
                    INSERT INTO audit_records (
                        call_id,
                        agent_id,
                        policy_version,
                        status,
                        risk_level,
                        human_review_required,
                        violations_json,
                        created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        result.call_id,
                        agent_id,
                        result.policy_version,
                        result.status.value,
                        result.risk_level.value,
                        int(result.human_review_required),
                        violations_json,
                        created_at,
                    ),
                )

        except sqlite3.IntegrityError as error:
            raise ValueError(
                f"Audit record already exists for call_id: {result.call_id}"
            ) from error

    def get_by_call_id(self, call_id: str):
        with self._get_connection() as connection:
            row = connection.execute(
                """
                SELECT *
                FROM audit_records
                WHERE call_id = ?
                """,
                (call_id,),
            ).fetchone()

        if row is None:
            return None

        record = dict(row)

        record["violations"] = json.loads(
            record.pop("violations_json")
        )

        record["human_review_required"] = bool(
            record["human_review_required"]
        )

        return record

    def get_summary(self):
        with self._get_connection() as connection:
            total = connection.execute(
                """
                SELECT COUNT(*) AS total
                FROM audit_records
                """
            ).fetchone()["total"]

            status_rows = connection.execute(
                """
                SELECT status, COUNT(*) AS count
                FROM audit_records
                GROUP BY status
                """
            ).fetchall()

            risk_rows = connection.execute(
                """
                SELECT risk_level, COUNT(*) AS count
                FROM audit_records
                GROUP BY risk_level
                """
            ).fetchall()

            review_required = connection.execute(
                """
                SELECT COUNT(*) AS count
                FROM audit_records
                WHERE human_review_required = 1
                """
            ).fetchone()["count"]

        status_distribution = {
            "PASS": 0,
            "VIOLATION": 0,
            "REVIEW": 0,
        }

        risk_distribution = {
            "LOW": 0,
            "MEDIUM": 0,
            "HIGH": 0,
            "CRITICAL": 0,
        }

        for row in status_rows:
            status_distribution[row["status"]] = row["count"]

        for row in risk_rows:
            risk_distribution[row["risk_level"]] = row["count"]

        return {
            "total_calls": total,
            "status_distribution": status_distribution,
            "risk_distribution": risk_distribution,
            "human_review_required": review_required,
        }

    def get_agent_statistics(self):
        with self._get_connection() as connection:
            rows = connection.execute(
                """
                SELECT
                    agent_id,
                    COUNT(*) AS total_calls,

                    SUM(
                        CASE
                            WHEN status = 'VIOLATION' THEN 1
                            ELSE 0
                        END
                    ) AS violation_calls,

                    SUM(
                        CASE
                            WHEN human_review_required = 1 THEN 1
                            ELSE 0
                        END
                    ) AS review_calls

                FROM audit_records

                GROUP BY agent_id

                ORDER BY
                    violation_calls DESC,
                    total_calls DESC,
                    agent_id ASC
                """
            ).fetchall()

        return [
            {
                "agent_id": row["agent_id"],
                "total_calls": row["total_calls"],
                "violation_calls": row["violation_calls"],
                "review_calls": row["review_calls"],
            }
            for row in rows
        ]
