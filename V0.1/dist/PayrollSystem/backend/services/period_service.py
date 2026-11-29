import sqlite3
from typing import List, Dict, Any, Optional
from ..database.connection import get_connection

class PeriodService:
    @staticmethod
    def list_periods() -> List[Dict[str, Any]]:
        conn = get_connection()
        try:
            rows = conn.execute("""
                SELECT p.*, coalesce(p.period_name, p.name) as period_name,
                       (SELECT count(*) FROM payroll_runs pr WHERE pr.period_id = p.id) as has_run
                FROM payroll_periods p
                ORDER BY p.start_date DESC
            """).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    @staticmethod
    def get_period(period_id: int) -> Optional[Dict[str, Any]]:
        conn = get_connection()
        try:
            row = conn.execute("SELECT p.*, coalesce(p.period_name, p.name) as period_name FROM payroll_periods p WHERE p.id = ?", (period_id,)).fetchone()
            return dict(row) if row else None
        finally:
            conn.close()

    @staticmethod
    def create_period(data: Dict[str, Any]) -> int:
        conn = get_connection()
        try:
            p_name = data.get("period_name") or data.get("name") or "Payroll Period"
            # Check existing columns
            cols = [r[1] for r in conn.execute("PRAGMA table_info(payroll_periods)").fetchall()]
            has_std_work = "standard_working_hours" in cols

            with conn:
                if has_std_work:
                    cur = conn.execute("""
                        INSERT INTO payroll_periods (
                            period_name, name, start_date, end_date,
                            working_days_divisor, standard_shift_hours, standard_working_hours,
                            ot_multiplier, status, notes
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Draft', ?)
                    """, (
                        p_name.strip(),
                        p_name.strip(),
                        data.get("start_date"),
                        data.get("end_date"),
                        int(data.get("working_days_divisor") or 25),
                        float(data.get("standard_shift_hours") or 8.0),
                        float(data.get("standard_shift_hours") or 8.0),
                        float(data.get("ot_multiplier") or 1.5),
                        data.get("notes")
                    ))
                else:
                    cur = conn.execute("""
                        INSERT INTO payroll_periods (
                            period_name, name, start_date, end_date,
                            working_days_divisor, standard_shift_hours,
                            ot_multiplier, status, notes
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, 'Draft', ?)
                    """, (
                        p_name.strip(),
                        p_name.strip(),
                        data.get("start_date"),
                        data.get("end_date"),
                        int(data.get("working_days_divisor") or 25),
                        float(data.get("standard_shift_hours") or 8.0),
                        float(data.get("ot_multiplier") or 1.5),
                        data.get("notes")
                    ))
                return cur.lastrowid
        finally:
            conn.close()

    @staticmethod
    def update_period(period_id: int, data: Dict[str, Any]) -> bool:
        conn = get_connection()
        try:
            p_name = data.get("period_name") or data.get("name") or "Payroll Period"
            with conn:
                conn.execute("""
                    UPDATE payroll_periods SET
                        period_name = ?, name = ?, start_date = ?, end_date = ?,
                        working_days_divisor = ?, standard_shift_hours = ?,
                        ot_multiplier = ?, notes = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ? AND status != 'Approved'
                """, (
                    p_name.strip(),
                    p_name.strip(),
                    data.get("start_date"),
                    data.get("end_date"),
                    int(data.get("working_days_divisor") or 25),
                    float(data.get("standard_shift_hours") or 8.0),
                    float(data.get("ot_multiplier") or 1.5),
                    data.get("notes"),
                    period_id
                ))
                return True
        finally:
            conn.close()

    @staticmethod
    def delete_period(period_id: int) -> bool:
        """
        Deletes a past payroll period and cleans associated runs, details, deductions, and bonuses.
        """
        conn = get_connection()
        try:
            with conn:
                conn.execute("DELETE FROM payroll_details WHERE run_id IN (SELECT id FROM payroll_runs WHERE period_id = ?)", (period_id,))
                conn.execute("DELETE FROM payroll_runs WHERE period_id = ?", (period_id,))
                conn.execute("DELETE FROM employee_deductions WHERE period_id = ?", (period_id,))
                conn.execute("DELETE FROM employee_bonuses WHERE period_id = ?", (period_id,))
                conn.execute("DELETE FROM payroll_periods WHERE id = ?", (period_id,))
                return True
        finally:
            conn.close()
