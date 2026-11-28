"""
Attendance and Shift Calculation Engine.
Calculates late minutes, working hours, and overtime hours.
Handles configurable shift times and overnight schedules safely.
"""

from datetime import datetime, time, date, timedelta
from typing import Dict, Any, Optional
from decimal import Decimal, ROUND_HALF_UP

def parse_time_str(val: Any) -> Optional[time]:
    """Parse time string like '08:00', '08:00:00', '8:00 AM' into datetime.time."""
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
        h = int(parts[0])
        m = int(parts[1])
        sec = int(parts[2]) if len(parts) > 2 else 0
        return time(h, m, sec)
    except Exception:
        return None

class AttendanceEngine:
    def __init__(
        self,
        default_start_time: str = "08:00",
        default_end_time: str = "17:00",
        ot_multiplier: float = 1.5
    ):
        self.default_start_time = parse_time_str(default_start_time) or time(8, 0)
        self.default_end_time = parse_time_str(default_end_time) or time(17, 0)
        self.ot_multiplier = ot_multiplier

    def calculate_day_attendance(
        self,
        in_time_str: Optional[str],
        out_time_str: Optional[str],
        scheduled_in: Optional[str] = None,
        scheduled_out: Optional[str] = None,
        is_overnight: bool = False,
        ref_date: Optional[date] = None
    ) -> Dict[str, Any]:
        """
        Calculates working hours, late minutes, and overtime hours for a single day.
        
        Rules:
        - Late attendance: If employee arrives after scheduled starting time, calculate
          the difference in minutes. If arrives before or exactly at scheduled start time,
          late minutes are zero.
        - Overtime: Calculate overtime when employee works beyond scheduled ending time.
          Normally after 5:00 PM.
        """
        base = ref_date or date(2026, 1, 1)
        sched_in_t = parse_time_str(scheduled_in) or self.default_start_time
        sched_out_t = parse_time_str(scheduled_out) or self.default_end_time

        act_in_t = parse_time_str(in_time_str)
        act_out_t = parse_time_str(out_time_str)

        # Scheduled datetime
        dt_sched_in = datetime.combine(base, sched_in_t)
        if is_overnight or sched_out_t < sched_in_t:
            dt_sched_out = datetime.combine(base + timedelta(days=1), sched_out_t)
        else:
            dt_sched_out = datetime.combine(base, sched_out_t)

        # If missing both In and Out
        if not act_in_t and not act_out_t:
            return {
                "in_time": None,
                "out_time": None,
                "working_hours": 0.0,
                "late_minutes": 0,
                "ot_hours": 0.0,
                "status": "Absent"
            }

        # Calculate Late Minutes
        late_minutes = 0
        if act_in_t:
            dt_act_in = datetime.combine(base, act_in_t)
            if dt_act_in > dt_sched_in:
                diff_sec = (dt_act_in - dt_sched_in).total_seconds()
                late_minutes = int(diff_sec // 60)

        # Calculate Overtime and Working Hours
        ot_hours = 0.0
        working_hours = 0.0

        if act_out_t:
            if is_overnight or (act_in_t and act_out_t < act_in_t):
                dt_act_out = datetime.combine(base + timedelta(days=1), act_out_t)
            else:
                dt_act_out = datetime.combine(base, act_out_t)

            if dt_act_out > dt_sched_out:
                ot_sec = (dt_act_out - dt_sched_out).total_seconds()
                ot_hours = round(ot_sec / 3600.0, 2)

            if act_in_t:
                dt_act_in = datetime.combine(base, act_in_t)
                total_worked_sec = max(0.0, (dt_act_out - dt_act_in).total_seconds())
                working_hours = round(total_worked_sec / 3600.0, 2)

        # Determine display status
        if late_minutes > 0:
            status = "Late"
        elif act_in_t or act_out_t:
            status = "Present"
        else:
            status = "Absent"

        return {
            "in_time": act_in_t.strftime("%H:%M") if act_in_t else None,
            "out_time": act_out_t.strftime("%H:%M") if act_out_t else None,
            "working_hours": working_hours,
            "late_minutes": max(0, late_minutes),
            "ot_hours": max(0.0, ot_hours),
            "status": status
        }
