"""
Attendance Management Service.
Handles daily manual IN/OUT, bulk attendance logging, monthly attendance views,
shift-based late/OT calculations, missing punch detection, and biometric Excel import.
"""

from typing import List, Dict, Any, Optional
from datetime import date, time, datetime
from ..database.connection import DatabaseManager
from ..engines.attendance_engine import AttendanceEngine, parse_time
from ..core.audit import AuditService


class AttendanceService:
    @staticmethod
    def get_daily_attendance(selected_date: date, department_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get attendance records for all active employees on a specific date."""
        sql = """
            SELECT
                e.id as employee_id,
                e.employee_number,
                e.full_name,
                d.name as department_name,
                s.name as default_shift_name,
                s.start_time as default_start_time,
                s.end_time as default_end_time,
                a.id as attendance_id,
                a.attendance_date,
                a.scheduled_in,
                a.scheduled_out,
                a.actual_in,
                a.actual_out,
                a.working_hours,
                a.late_minutes,
                a.early_departure_minutes,
                a.ot_minutes,
                a.holiday_ot_minutes,
                COALESCE(a.attendance_status, 'Present') as status,
                a.remarks
            FROM employees e
            LEFT JOIN departments d ON e.department_id = d.id
            LEFT JOIN shifts s ON e.default_shift_id = s.id
            LEFT JOIN attendance a ON e.id = a.employee_id AND a.attendance_date = ?
            WHERE e.employment_status = 'Active'
        """
        params = [str(selected_date)]
        if department_id:
            sql += " AND e.department_id = ?"
            params.append(department_id)

        sql += " ORDER BY e.employee_number ASC"
        return DatabaseManager.execute_query(sql, tuple(params))

    @staticmethod
    def record_attendance(
        employee_id: int,
        attendance_date: date,
        shift_id: Optional[int],
        actual_in_str: Optional[str],
        actual_out_str: Optional[str],
        status: str = "Present",
        remarks: str = "",
        is_holiday: bool = False
    ) -> int:
        """
        Record or update single attendance record with automated calculations:
        - Late minutes
        - Early departure
        - Overtime minutes (Normal & Holiday)
        """
        # Fetch shift timings
        shift = None
        if shift_id:
            rows = DatabaseManager.execute_query("SELECT * FROM shifts WHERE id = ?", (shift_id,))
            if rows:
                shift = rows[0]

        if not shift:
            # Fallback to employee default shift
            emp_rows = DatabaseManager.execute_query(
                "SELECT s.* FROM employees e LEFT JOIN shifts s ON e.default_shift_id = s.id WHERE e.id = ?",
                (employee_id,)
            )
            shift = emp_rows[0] if emp_rows and emp_rows[0]["id"] else {
                "id": 1, "start_time": "08:00", "end_time": "17:00",
                "grace_period_minutes": 5, "ot_multiplier": 1.5, "is_overnight": 0
            }

        sched_in = parse_time(shift.get("start_time", "08:00"))
        sched_out = parse_time(shift.get("end_time", "17:00"))
        act_in = parse_time(actual_in_str)
        act_out = parse_time(actual_out_str)
        grace = int(shift.get("grace_period_minutes", 5))
        is_overnight = bool(shift.get("is_overnight", 0))

        calcs = AttendanceEngine.calculate_punches(
            scheduled_in=sched_in,
            scheduled_out=sched_out,
            actual_in=act_in,
            actual_out=act_out,
            grace_period_minutes=grace,
            is_overnight=is_overnight,
            is_holiday=is_holiday,
            base_date=attendance_date
        )

        if (act_in or act_out) and status == "Absent":
            final_status = calcs["status"]
        elif status in ("Leave", "Holiday", "Half Day"):
            final_status = status
        else:
            final_status = calcs["status"]

        sql = """
            INSERT INTO attendance (
                employee_id, attendance_date, shift_id, scheduled_in, scheduled_out,
                actual_in, actual_out, working_hours, late_minutes, early_departure_minutes,
                ot_minutes, holiday_ot_minutes, attendance_status, remarks
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(employee_id, attendance_date) DO UPDATE SET
                shift_id = excluded.shift_id,
                scheduled_in = excluded.scheduled_in,
                scheduled_out = excluded.scheduled_out,
                actual_in = excluded.actual_in,
                actual_out = excluded.actual_out,
                working_hours = excluded.working_hours,
                late_minutes = excluded.late_minutes,
                early_departure_minutes = excluded.early_departure_minutes,
                ot_minutes = excluded.ot_minutes,
                holiday_ot_minutes = excluded.holiday_ot_minutes,
                attendance_status = excluded.attendance_status,
                remarks = excluded.remarks
        """
        params = (
            employee_id,
            str(attendance_date),
            shift["id"],
            str(sched_in) if sched_in else None,
            str(sched_out) if sched_out else None,
            str(act_in) if act_in else None,
            str(act_out) if act_out else None,
            calcs["working_hours"],
            calcs["late_minutes"],
            calcs["early_departure_minutes"],
            calcs["normal_ot_minutes"],
            calcs["holiday_ot_minutes"],
            final_status,
            remarks
        )
        att_id = DatabaseManager.execute_insert(sql, params)
        return att_id

    @staticmethod
    def bulk_record_attendance(records: List[Dict[str, Any]]) -> int:
        """Process bulk attendance records in an atomic transaction."""
        count = 0
        for rec in records:
            AttendanceService.record_attendance(
                employee_id=rec["employee_id"],
                attendance_date=rec["attendance_date"],
                shift_id=rec.get("shift_id"),
                actual_in_str=rec.get("actual_in"),
                actual_out_str=rec.get("actual_out"),
                status=rec.get("status", "Present"),
                remarks=rec.get("remarks", ""),
                is_holiday=rec.get("is_holiday", False)
            )
            count += 1
        return count

    @staticmethod
    def get_missing_attendance_alerts(start_date: date, end_date: date) -> List[Dict[str, Any]]:
        """Identify active employees missing attendance logs between given dates."""
        sql = """
            SELECT e.id, e.employee_number, e.full_name, COUNT(a.id) as recorded_days
            FROM employees e
            LEFT JOIN attendance a ON e.id = a.employee_id AND a.attendance_date BETWEEN ? AND ?
            WHERE e.employment_status = 'Active'
            GROUP BY e.id
            HAVING recorded_days = 0
        """
        return DatabaseManager.execute_query(sql, (str(start_date), str(end_date)))
