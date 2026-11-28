"""
Audit Logging Service.
Logs all modifications, approvals, recalculations, and administrative actions
with user name, timestamp, previous value, new value, and reason.
"""

import json
from typing import Optional, Any
from ..database.connection import DatabaseManager
from .security import UserSession


class AuditService:
    @staticmethod
    def log(
        action: str,
        record_type: str,
        record_id: Optional[Any] = None,
        previous_value: Optional[Any] = None,
        new_value: Optional[Any] = None,
        reason: Optional[str] = None
    ):
        """Record an audit trail entry in the database."""
        user = UserSession.get_user()
        username = user.get("username", "System") if user else "System"

        prev_str = json.dumps(previous_value, default=str) if isinstance(previous_value, (dict, list)) else str(previous_value or "")
        new_str = json.dumps(new_value, default=str) if isinstance(new_value, (dict, list)) else str(new_value or "")

        sql = """
            INSERT INTO audit_logs (user_name, action, record_type, record_id, previous_value, new_value, reason)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        try:
            DatabaseManager.execute_insert(
                sql,
                (username, action, record_type, str(record_id or ""), prev_str, new_str, reason or "")
            )
        except Exception as e:
            # Audit log failure should never crash the primary business logic
            print(f"Audit log warning: {e}")

    @staticmethod
    def get_recent_logs(limit: int = 100) -> list[dict[str, Any]]:
        """Retrieve recent audit logs."""
        sql = "SELECT * FROM audit_logs ORDER BY created_at DESC LIMIT ?"
        return DatabaseManager.execute_query(sql, (limit,))
