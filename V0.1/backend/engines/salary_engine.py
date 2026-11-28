"""
Salary Calculation Engine with Financial Decimal Precision.
Formulas:
- Salary per Day = Basic Salary / Working Days
- Salary per Hour = (Basic Salary / Working Days) / Shift Hours
- Salary per Minute = ((Basic Salary / Working Days) / Shift Hours) / 60
- Late Deduction = Total Late Minutes * Salary per Minute
- Normal OT Hourly Rate = Salary per Hour * OT Multiplier (default 1.5)
- OT Payment = Total OT Hours * Normal OT Hourly Rate
"""

from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, Any, Union

def to_decimal(val: Any) -> Decimal:
    """Safely convert any numeric/string value to Decimal."""
    if val is None:
        return Decimal("0.00")
    if isinstance(val, Decimal):
        return val
    try:
        s = str(val).strip()
        if not s or s.lower() in ("none", "null", ""):
            return Decimal("0.00")
        return Decimal(s)
    except Exception:
        return Decimal("0.00")

def round_currency(val: Union[Decimal, float, int]) -> Decimal:
    """Round to 2 decimal places using standard financial ROUND_HALF_UP."""
    d = to_decimal(val)
    return d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

class SalaryEngine:
    def __init__(
        self,
        working_days_divisor: Union[Decimal, int, float] = Decimal("25"),
        standard_shift_hours: Union[Decimal, int, float] = Decimal("8.0"),
        ot_multiplier: Union[Decimal, int, float] = Decimal("1.5")
    ):
        self.working_days_divisor = to_decimal(working_days_divisor)
        self.standard_shift_hours = to_decimal(standard_shift_hours)
        self.ot_multiplier = to_decimal(ot_multiplier)

    def calculate_rates(self, basic_salary: Union[Decimal, float, int]) -> Dict[str, Decimal]:
        """
        Calculate salary per day, per hour, and per minute.
        Preserves full internal precision.
        """
        basic = to_decimal(basic_salary)
        
        # Salary per Day = Basic Salary / Working Days
        if self.working_days_divisor > 0:
            daily_rate = basic / self.working_days_divisor
        else:
            daily_rate = Decimal("0")

        # Salary per Hour = (Basic Salary / Working Days) / Shift Hours
        if self.standard_shift_hours > 0:
            hourly_rate = daily_rate / self.standard_shift_hours
        else:
            hourly_rate = Decimal("0")

        # Salary per Minute = ((Basic Salary / Working Days) / Shift Hours) / 60
        minute_rate = hourly_rate / Decimal("60")

        return {
            "basic_salary": basic,
            "daily_rate": daily_rate,
            "hourly_rate": hourly_rate,
            "minute_rate": minute_rate,
            "display_basic": round_currency(basic),
            "display_daily": round_currency(daily_rate),
            "display_hourly": round_currency(hourly_rate),
            "display_minute": minute_rate.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)
        }

    def calculate_late_deduction(
        self,
        basic_salary: Union[Decimal, float, int],
        total_late_minutes: int
    ) -> Decimal:
        """
        Late Deduction = Total Late Minutes * Salary per Minute
        """
        if total_late_minutes <= 0:
            return Decimal("0.00")
        rates = self.calculate_rates(basic_salary)
        deduction = Decimal(str(total_late_minutes)) * rates["minute_rate"]
        return round_currency(deduction)

    def calculate_overtime(
        self,
        basic_salary: Union[Decimal, float, int],
        total_ot_hours: Union[Decimal, float, int],
        multiplier: Union[Decimal, float, int, None] = None
    ) -> Dict[str, Decimal]:
        """
        Normal OT Hourly Rate = Salary per Hour * OT Multiplier
        OT Payment = Total OT Hours * Normal OT Hourly Rate
        """
        ot_hours = to_decimal(total_ot_hours)
        if ot_hours <= 0:
            rates = self.calculate_rates(basic_salary)
            mult = to_decimal(multiplier) if multiplier is not None else self.ot_multiplier
            return {
                "ot_hours": Decimal("0.00"),
                "ot_rate": round_currency(rates["hourly_rate"] * mult),
                "ot_payment": Decimal("0.00")
            }

        rates = self.calculate_rates(basic_salary)
        mult = to_decimal(multiplier) if multiplier is not None else self.ot_multiplier
        ot_rate = rates["hourly_rate"] * mult
        ot_payment = ot_hours * ot_rate

        return {
            "ot_hours": round_currency(ot_hours),
            "ot_rate": round_currency(ot_rate),
            "ot_payment": round_currency(ot_payment)
        }
