"""
Attendance and Shift Calculation Engine.
Calculates late minutes, early departure minutes, normal OT, and holiday/double OT.
Handles configurable grace periods and overnight shifts.
"""

from datetime import datetime, time, timedelta, date
from typing import Dict, Any, Optional


def parse_time(val) -> Optional[time]:
    """Parse time object or string formatted like 'HH:MM', 'HH:MM:SS', or 12-hour AM/PM."""
    if not val:
        return None
    if isinstance(val, time):
        return val
    s = str(val).strip()
    if not s or s.lower() in ("none", "null", "-", ""):
        return None
    for fmt in ("%H:%M:%S", "%H:%M", "%I:%M:%S %p", "%I:%M %p"):
        try:
            return datetime.strptime(s, fmt).time()
        except ValueError:
            pass
    try:
        parts = s.split(":")
        return time(int(parts[0]), int(parts[1]), int(parts[2]) if len(parts) > 2 else 0)
    except Exception:
        return None


class AttendanceEngine:
    @staticmethod
    def calculate_punches(
        scheduled_in: time,
        scheduled_out: time,
        actual_in: Optional[time],
        actual_out: Optional[time],
        grace_period_minutes: int = 5,
        is_overnight: bool = False,
        is_holiday: bool = False,
        base_date: Optional[date] = None
    ) -> Dict[str, Any]:
        """
        Calculate attendance timings:
        - Late minutes = Actual IN - Scheduled IN (if > grace period)
        - Early departure = Scheduled OUT - Actual OUT
        - OT minutes = Actual OUT - Scheduled OUT
        - Total working hours
        """
        if not base_date:
            base_date = date(2026, 1, 1)

        dt_sched_in = datetime.combine(base_date, scheduled_in)

        # Scheduled OUT
        if is_overnight or scheduled_out < scheduled_in:
            dt_sched_out = datetime.combine(base_date + timedelta(days=1), scheduled_out)
        else:
            dt_sched_out = datetime.combine(base_date, scheduled_out)

        # If neither IN nor OUT was recorded, employee is Absent
        if not actual_in and not actual_out:
            return {
                "late_minutes": 0,
                "early_departure_minutes": 0,
                "normal_ot_minutes": 0,
                "holiday_ot_minutes": 0,
                "total_ot_minutes": 0,
                "working_hours": 0.0,
                "status": "Absent"
            }

        # 1. Late Calculation (requires only actual_in)
        late_minutes = 0
        if actual_in:
            dt_act_in = datetime.combine(base_date, actual_in)
            if dt_act_in > dt_sched_in:
                diff_minutes = int((dt_act_in - dt_sched_in).total_seconds() / 60)
                if diff_minutes > grace_period_minutes:
                    late_minutes = diff_minutes - grace_period_minutes

        # 2. Early Departure and Overtime Calculation (requires actual_out)
        early_departure_minutes = 0
        normal_ot_minutes = 0
        holiday_ot_minutes = 0
        working_hours = 0.0

        if actual_out:
            if is_overnight or (actual_in and actual_out < actual_in):
                dt_act_out = datetime.combine(base_date + timedelta(days=1), actual_out)
            else:
                dt_act_out = datetime.combine(base_date, actual_out)

            if dt_act_out < dt_sched_out:
                early_departure_minutes = int((dt_sched_out - dt_act_out).total_seconds() / 60)

            if dt_act_out > dt_sched_out:
                total_ot = int((dt_act_out - dt_sched_out).total_seconds() / 60)
                if is_holiday:
                    holiday_ot_minutes = total_ot
                else:
                    normal_ot_minutes = total_ot

            if actual_in:
                total_worked_seconds = max(0, (dt_act_out - dt_act_in).total_seconds())
                working_hours = round(total_worked_seconds / 3600.0, 2)

        total_ot_minutes = normal_ot_minutes + holiday_ot_minutes

        # Determine attendance status
        if late_minutes > 0:
            status = "Late"
        elif actual_in or actual_out:
            status = "Present"
        else:
            status = "Absent"

        return {
            "late_minutes": max(0, late_minutes),
            "early_departure_minutes": max(0, early_departure_minutes),
            "normal_ot_minutes": max(0, normal_ot_minutes),
            "holiday_ot_minutes": max(0, holiday_ot_minutes),
            "total_ot_minutes": max(0, total_ot_minutes),
            "working_hours": working_hours,
            "status": status
        }
