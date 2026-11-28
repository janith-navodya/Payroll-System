"""
Leave Management Service.
Handles leave applications, approvals, leave balances, and no-pay calculations.
"""

from typing import List, Dict, Any, Optional
from datetime import date
from ..database.connection import DatabaseManager
from ..core.audit import AuditService


class LeaveService:
    @staticmethod
    def get_leave_types() -> List[Dict[str, Any]]:
        return DatabaseManager.execute_query("SELECT * FROM leave_types ORDER BY id ASC")

    @staticmethod
    def get_employee_balances(employee_id: int, year: int) -> List[Dict[str, Any]]:
        """Fetch or initialize leave balances for an employee for the given year."""
        types = LeaveService.get_leave_types()
        results = []
        for lt in types:
            sql = "SELECT * FROM leave_balances WHERE employee_id = ? AND leave_type_id = ? AND year = ?"
            rows = DatabaseManager.execute_query(sql, (employee_id, lt["id"], year))
            if rows:
                b = rows[0]
            else:
                entitled = float(lt.get("default_entitlement", 14))
                ins_sql = """
                    INSERT INTO leave_balances (employee_id, leave_type_id, year, entitled_days, taken_days, balance_days)
                    VALUES (?, ?, ?, ?, 0.0, ?)
                """
                DatabaseManager.execute_insert(ins_sql, (employee_id, lt["id"], year, entitled, entitled))
                b = {
                    "employee_id": employee_id,
                    "leave_type_id": lt["id"],
                    "year": year,
                    "entitled_days": entitled,
                    "taken_days": 0.0,
                    "balance_days": entitled
                }
            b["leave_type_name"] = lt["name"]
            b["is_paid"] = lt["is_paid"]
            results.append(b)
        return results

    @staticmethod
    def apply_leave(
        employee_id: int,
        leave_type_id: int,
        start_date: date,
        end_date: date,
        total_days: float,
        reason: str
    ) -> int:
        """Submit a leave application."""
        sql = """
            INSERT INTO leave_applications (employee_id, leave_type_id, start_date, end_date, total_days, reason, status)
            VALUES (?, ?, ?, ?, ?, ?, 'Pending')
        """
        app_id = DatabaseManager.execute_insert(sql, (employee_id, leave_type_id, str(start_date), str(end_date), total_days, reason))
        AuditService.log("APPLY_LEAVE", "leave_applications", app_id, None, {"days": total_days, "reason": reason})
        return app_id

    @staticmethod
    def approve_leave(application_id: int, approved_by: str, status: str = "Approved"):
        """Approve or reject leave application and update balance."""
        rows = DatabaseManager.execute_query("SELECT * FROM leave_applications WHERE id = ?", (application_id,))
        if not rows:
            return
        app = rows[0]
        DatabaseManager.execute_non_query(
            "UPDATE leave_applications SET status = ?, approved_by = ?, approved_at = CURRENT_TIMESTAMP WHERE id = ?",
            (status, approved_by, application_id)
        )

        if status == "Approved":
            year = int(str(app["start_date"]).split("-")[0])
            DatabaseManager.execute_non_query(
                """
                UPDATE leave_balances
                SET taken_days = taken_days + ?,
                    balance_days = balance_days - ?
                WHERE employee_id = ? AND leave_type_id = ? AND year = ?
                """,
                (app["total_days"], app["total_days"], app["employee_id"], app["leave_type_id"], year)
            )

        AuditService.log("APPROVE_LEAVE", "leave_applications", application_id, app.get("status"), status, f"By {approved_by}")

    @staticmethod
    def get_pending_leave_count() -> int:
        """Count pending leave requests for dashboard alert."""
        rows = DatabaseManager.execute_query("SELECT COUNT(*) as cnt FROM leave_applications WHERE status = 'Pending'")
        return rows[0]["cnt"] if rows else 0
