import sqlite3
from typing import List, Dict, Any, Optional
from datetime import date
from ..database.connection import get_connection
from ..engines.attendance_engine import AttendanceEngine

class AttendanceService:
    @staticmethod
    def get_daily_sheet(target_date: str) -> List[Dict[str, Any]]:
        """
        Loads all active employees and their attendance records for the given date.
        If an employee has no record yet, pre-fills with blank/default so user can enter easily.
        """
        conn = get_connection()
        try:
            # Active employees with shift times
            employees = conn.execute("""
                SELECT e.id, e.employee_number, e.full_name, e.designation,
                       s.start_time as shift_start, s.end_time as shift_end, s.is_overnight
                FROM employees e
                LEFT JOIN shifts s ON e.shift_id = s.id
                WHERE e.employment_status = 'Active'
                ORDER BY e.employee_number ASC
            """).fetchall()

            # Existing attendance for target_date
            records = conn.execute("""
                SELECT * FROM attendance WHERE attendance_date = ?
            """, (target_date,)).fetchall()
            rec_map = {r["employee_id"]: dict(r) for r in records}

            results = []
            for emp in employees:
                emp_id = emp["id"]
                att = rec_map.get(emp_id)
                if att:
                    results.append({
                        "employee_id": emp_id,
                        "employee_number": emp["employee_number"],
                        "employee_name": emp["full_name"],
                        "attendance_date": target_date,
                        "in_time": att.get("in_time") or "",
                        "out_time": att.get("out_time") or "",
                        "working_hours": float(att.get("working_hours") or 0.0),
                        "late_minutes": int(att.get("late_minutes") or 0),
                        "ot_hours": float(att.get("ot_hours") or 0.0),
                        "attendance_status": att.get("attendance_status") or "Present",
                        "remarks": att.get("remarks") or "",
                        "shift_start": emp["shift_start"] or "08:00",
                        "shift_end": emp["shift_end"] or "17:00"
                    })
                else:
                    results.append({
                        "employee_id": emp_id,
                        "employee_number": emp["employee_number"],
                        "employee_name": emp["full_name"],
                        "attendance_date": target_date,
                        "in_time": "",
                        "out_time": "",
                        "working_hours": 0.0,
                        "late_minutes": 0,
                        "ot_hours": 0.0,
                        "attendance_status": "Absent",
                        "remarks": "",
                        "shift_start": emp["shift_start"] or "08:00",
                        "shift_end": emp["shift_end"] or "17:00"
                    })
            return results
        finally:
            conn.close()

    @staticmethod
    def save_daily_sheet(target_date: str, rows: List[Dict[str, Any]]) -> int:
        """
        Saves or updates daily attendance for multiple employees.
        Recalculates working hours, late minutes, and overtime hours automatically.
        """
        conn = get_connection()
        saved_count = 0
        try:
            # Load default shift and settings
            settings_rows = conn.execute("SELECT key, value FROM app_settings").fetchall()
            settings = {r["key"]: r["value"] for r in settings_rows}
            default_start = settings.get("standard_start_time", "08:00")
            default_end = settings.get("standard_end_time", "17:00")
            engine = AttendanceEngine(default_start_time=default_start, default_end_time=default_end)

            with conn:
                for row in rows:
                    emp_id = int(row["employee_id"])
                    in_t = row.get("in_time", "").strip() or None
                    out_t = row.get("out_time", "").strip() or None
                    shift_start = row.get("shift_start", default_start)
                    shift_end = row.get("shift_end", default_end)
                    remarks = row.get("remarks", "")

                    calc = engine.calculate_day_attendance(
                        in_time_str=in_t,
                        out_time_str=out_t,
                        scheduled_in=shift_start,
                        scheduled_out=shift_end
                    )

                    conn.execute("""
                        INSERT INTO attendance (
                            employee_id, attendance_date, in_time, out_time,
                            working_hours, late_minutes, ot_hours, attendance_status, remarks, updated_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                        ON CONFLICT(employee_id, attendance_date) DO UPDATE SET
                            in_time = excluded.in_time,
                            out_time = excluded.out_time,
                            working_hours = excluded.working_hours,
                            late_minutes = excluded.late_minutes,
                            ot_hours = excluded.ot_hours,
                            attendance_status = excluded.attendance_status,
                            remarks = excluded.remarks,
                            updated_at = CURRENT_TIMESTAMP
                    """, (
                        emp_id, target_date, calc["in_time"], calc["out_time"],
                        calc["working_hours"], calc["late_minutes"], calc["ot_hours"],
                        calc["status"], remarks
                    ))
                    saved_count += 1
            return saved_count
        finally:
            conn.close()

    @staticmethod
    def get_attendance_range(
        start_date: str,
        end_date: str,
        employee_id: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        conn = get_connection()
        try:
            query = """
                SELECT a.*, e.employee_number, e.full_name as employee_name, e.designation
                FROM attendance a
                JOIN employees e ON a.employee_id = e.id
                WHERE a.attendance_date BETWEEN ? AND ?
            """
            params = [start_date, end_date]
            if employee_id:
                query += " AND a.employee_id = ?"
                params.append(employee_id)
            query += " ORDER BY a.attendance_date DESC, e.employee_number ASC"
            rows = conn.execute(query, params).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    @staticmethod
    def get_period_totals(start_date: str, end_date: str) -> Dict[int, Dict[str, Any]]:
        """
        Aggregates total present days, late minutes, and OT hours per employee for the period.
        """
        conn = get_connection()
        try:
            rows = conn.execute("""
                SELECT employee_id,
                       count(CASE WHEN (in_time IS NOT NULL OR out_time IS NOT NULL) THEN 1 END) as present_days,
                       sum(late_minutes) as total_late_minutes,
                       sum(ot_hours) as total_ot_hours,
                       sum(working_hours) as total_working_hours
                FROM attendance
                WHERE attendance_date BETWEEN ? AND ?
                GROUP BY employee_id
            """, (start_date, end_date)).fetchall()

            totals = {}
            for r in rows:
                totals[r["employee_id"]] = {
                    "present_days": r["present_days"] or 0,
                    "total_late_minutes": r["total_late_minutes"] or 0,
                    "total_ot_hours": float(r["total_ot_hours"] or 0.0),
                    "total_working_hours": float(r["total_working_hours"] or 0.0)
                }
            return totals
        finally:
            conn.close()
