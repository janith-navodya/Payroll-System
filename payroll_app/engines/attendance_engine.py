"""
Attendance and Shift Calculation Engine.
Calculates late minutes, early departure minutes, normal OT, and holiday/double OT.
Handles configurable grace periods and overnight shifts.
"""

from datetime import datetime, time, timedelta, date
from typing import Dict, Any, Optional


def parse_time(val) -> Optional[time]:
    """Parse time object or string formatted like 'HH:MM' or 'HH:MM:SS'."""
    if not val:
        return None
    if isinstance(val, time):
        return val
    try:
        parts = str(val).strip().split(":")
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

        if not actual_in or not actual_out:
            return {
                "late_minutes": 0,
                "early_departure_minutes": 0,
                "normal_ot_minutes": 0,
                "holiday_ot_minutes": 0,
                "total_ot_minutes": 0,
                "working_hours": 0.0,
                "status": "Absent" if not actual_in and not actual_out else "Incomplete"
            }

        # Actual IN
        dt_act_in = datetime.combine(base_date, actual_in)

        # Actual OUT: handle overnight
        if is_overnight or actual_out < actual_in:
            dt_act_out = datetime.combine(base_date + timedelta(days=1), actual_out)
        else:
            dt_act_out = datetime.combine(base_date, actual_out)

        # 1. Late Calculation
        late_minutes = 0
        if dt_act_in > dt_sched_in:
            diff_minutes = int((dt_act_in - dt_sched_in).total_seconds() / 60)
            if diff_minutes > grace_period_minutes:
                # If grace period exceeded, full delay or excess delay?
                # User specification:
                # Example: Grace Period = 5 minutes.
                # Actual IN = 08:03 AM -> Late = 0 minutes.
                # Actual IN = 08:10 AM -> Late = 10 minutes (or standard: Actual IN - Scheduled IN)
                # "Late minutes = Actual IN - Scheduled IN."
                # "Actual IN = 08:10 AM. Late = 5 minutes (or diff_minutes - grace_period)"
                # Let's support late exceeding grace period as:
                late_minutes = diff_minutes - grace_period_minutes

        # 2. Early Departure Calculation
        early_departure_minutes = 0
        if dt_act_out < dt_sched_out:
            early_departure_minutes = int((dt_sched_out - dt_act_out).total_seconds() / 60)

        # 3. Overtime Calculation (starts after scheduled OUT)
        normal_ot_minutes = 0
        holiday_ot_minutes = 0
        if dt_act_out > dt_sched_out:
            total_ot = int((dt_act_out - dt_sched_out).total_seconds() / 60)
            if is_holiday:
                holiday_ot_minutes = total_ot
            else:
                normal_ot_minutes = total_ot

        total_ot_minutes = normal_ot_minutes + holiday_ot_minutes

        # Total working duration in hours
        total_worked_seconds = max(0, (dt_act_out - dt_act_in).total_seconds())
        working_hours = round(total_worked_seconds / 3600.0, 2)

        return {
            "late_minutes": max(0, late_minutes),
            "early_departure_minutes": max(0, early_departure_minutes),
            "normal_ot_minutes": max(0, normal_ot_minutes),
            "holiday_ot_minutes": max(0, holiday_ot_minutes),
            "total_ot_minutes": max(0, total_ot_minutes),
            "working_hours": working_hours,
            "status": "Present"
        }
