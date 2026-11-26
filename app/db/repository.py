from datetime import datetime, timezone
import json
import sqlite3
from typing import Any
from uuid import uuid4

from app.models.schemas import TaskResponse, TaskStatus


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _loads_or_none(raw: str | None) -> dict[str, Any] | None:
    if not raw:
        return None
    return json.loads(raw)


def _row_to_task(row: sqlite3.Row) -> TaskResponse:
    return TaskResponse(
        id=row["id"],
        skill_type=row["skill_type"],
        status=TaskStatus(row["status"]),
        raw_input=row["raw_input"],
        llm_output=_loads_or_none(row["llm_output"]),
        proposed_action=_loads_or_none(row["proposed_action"]),
        confidence=row["confidence"],
        created_at=datetime.fromisoformat(row["created_at"]),
        updated_at=datetime.fromisoformat(row["updated_at"]),
    )


class TaskRepository:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self.conn = conn

    def create_task(self, skill_type: str, raw_input: str) -> TaskResponse:
        task_id = str(uuid4())
        now = _now_iso()
        status = TaskStatus.RECEIVED.value

        self.conn.execute(
            """
            INSERT INTO tasks (
                id, skill_type, status, raw_input,
                llm_output, proposed_action, confidence,
                created_at, updated_at
            ) VALUES (?, ?, ?, ?, NULL, NULL, NULL, ?, ?)
            """,
            (task_id, skill_type, status, raw_input, now, now),
        )
        self.conn.commit()
        return self.get_task(task_id)

    def get_task(self, task_id: str) -> TaskResponse | None:
        cur = self.conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        row = cur.fetchone()
        return _row_to_task(row) if row else None

    def list_tasks(self, status: TaskStatus | None = None) -> list[TaskResponse]:
        if status:
            cur = self.conn.execute(
                "SELECT * FROM tasks WHERE status = ? ORDER BY created_at DESC",
                (status.value,),
            )
        else:
            cur = self.conn.execute("SELECT * FROM tasks ORDER BY created_at DESC")
        return [_row_to_task(r) for r in cur.fetchall()]

    def update_task_analysis(
        self,
        task_id: str,
        status: TaskStatus,
        llm_output: dict[str, Any] | None,
        proposed_action: dict[str, Any] | None,
        confidence: float | None,
    ) -> TaskResponse:
        now = _now_iso()
        self.conn.execute(
            """
            UPDATE tasks
            SET status = ?,
                llm_output = ?,
                proposed_action = ?,
                confidence = ?,
                updated_at = ?
            WHERE id = ?
            """,
            (
                status.value,
                json.dumps(llm_output, ensure_ascii=False) if llm_output is not None else None,
                json.dumps(proposed_action, ensure_ascii=False) if proposed_action is not None else None,
                confidence,
                now,
                task_id,
            ),
        )
        self.conn.commit()
        return self.get_task(task_id)

    def add_log(self, task_id: str, step: str, level: str, message: str) -> None:
        self.conn.execute(
            """
            INSERT INTO execution_logs (task_id, step, level, message, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (task_id, step, level, message, _now_iso()),
        )
        self.conn.commit()

    def add_decision(
        self,
        task_id: str,
        actor: str,
        decision: str,
        final_payload: dict[str, Any] | None = None,
        comment: str | None = None,
    ) -> None:
        self.conn.execute(
            """
            INSERT INTO decision_audits (
                task_id, actor, decision, final_payload, comment, decided_at
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                task_id,
                actor,
                decision,
                json.dumps(final_payload, ensure_ascii=False) if final_payload is not None else None,
                comment,
                _now_iso(),
            ),
        )
        self.conn.commit()