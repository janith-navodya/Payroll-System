"""
Salary Calculation Engine for Sri Lankan Payroll System.
Implements exact institute salary formulas using Decimal arithmetic for financial precision.

Formulas:
- Working Days Divisor = 25 (default)
- Working Hours = 8
- Daily Salary = Basic Salary / Working Days Divisor
- Hourly Salary = Daily Salary / Standard Working Hours
- Minute Salary = Hourly Salary / 60
- Late Deduction = Total Late Minutes * Minute Salary * Late Multiplier
- OT Hourly Rate = Hourly Salary * OT Multiplier (default 1.5)
- OT Amount = Total OT Hours * OT Hourly Rate = (Total OT Minutes / 60) * OT Hourly Rate
"""

from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, Any, Optional
from datetime import date


def to_decimal(val) -> Decimal:
    """Safely convert any numeric/string value to Decimal."""
    if val is None:
        return Decimal("0.00")
    if isinstance(val, Decimal):
        return val
    try:
        return Decimal(str(val))
    except Exception:
        return Decimal("0.00")


def round_currency(val: Decimal) -> Decimal:
    """Round to 2 decimal places using standard financial ROUND_HALF_UP."""
    return val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


class SalaryEngine:
    def __init__(
        self,
        working_days_divisor: Decimal = Decimal("25"),
        standard_working_hours: Decimal = Decimal("8"),
        ot_multiplier: Decimal = Decimal("1.5"),
        double_ot_multiplier: Decimal = Decimal("2.0"),
        late_multiplier: Decimal = Decimal("1.0")
    ):
        self.working_days_divisor = to_decimal(working_days_divisor)
        self.standard_working_hours = to_decimal(standard_working_hours)
        self.ot_multiplier = to_decimal(ot_multiplier)
        self.double_ot_multiplier = to_decimal(double_ot_multiplier)
        self.late_multiplier = to_decimal(late_multiplier)

    def calculate_rates(self, basic_salary: Decimal) -> Dict[str, Decimal]:
        """
        Calculate daily, hourly, and minute rates from basic salary.
        Preserves high precision internally.
        """
        basic = to_decimal(basic_salary)
        if self.working_days_divisor <= 0:
            daily = Decimal("0")
        else:
            daily = basic / self.working_days_divisor

        if self.standard_working_hours <= 0:
            hourly = Decimal("0")
        else:
            hourly = daily / self.standard_working_hours

        minute = hourly / Decimal("60")

        return {
            "basic_salary": basic,
            "daily_rate": daily,
            "hourly_rate": hourly,
            "minute_rate": minute
        }

    def calculate_late_deduction(
        self,
        basic_salary: Decimal,
        late_minutes: int,
        multiplier: Optional[Decimal] = None
    ) -> Decimal:
        """
        Late Deduction = Total Late Minutes * Minute Salary * Late Deduction Multiplier.
        """
        if late_minutes <= 0:
            return Decimal("0.00")
        mult = to_decimal(multiplier) if multiplier is not None else self.late_multiplier
        rates = self.calculate_rates(basic_salary)
        deduction = Decimal(str(late_minutes)) * rates["minute_rate"] * mult
        return round_currency(deduction)

    def calculate_overtime_amount(
        self,
        basic_salary: Decimal,
        ot_minutes: int,
        multiplier: Optional[Decimal] = None
    ) -> Dict[str, Any]:
        """
        OT Hourly Rate = Hourly Salary * OT Multiplier.
        OT Amount = (Total OT Minutes / 60) * OT Hourly Rate.
        Calculates using actual minutes without premature rounding.
        """
        if ot_minutes <= 0:
            return {
                "ot_hours": Decimal("0.00"),
                "ot_rate": Decimal("0.00"),
                "ot_amount": Decimal("0.00")
            }

        mult = to_decimal(multiplier) if multiplier is not None else self.ot_multiplier
        rates = self.calculate_rates(basic_salary)
        ot_rate = rates["hourly_rate"] * mult

        ot_hours = Decimal(str(ot_minutes)) / Decimal("60")
        ot_amount = ot_hours * ot_rate

        return {
            "ot_hours": round_currency(ot_hours),
            "ot_rate": round_currency(ot_rate),
            "ot_amount": round_currency(ot_amount)
        }

    def calculate_prorated_basic(
        self,
        basic_salary: Decimal,
        method: str,
        worked_days: int,
        calendar_days: int = 30,
        working_days_in_period: int = 25
    ) -> Decimal:
        """
        Calculate partial month salary for joining/resigning mid-period.
        Methods:
          - 'fixed_divisor': (Basic / Working Days Divisor) * worked_days
          - 'actual_calendar_days': (Basic / calendar_days) * worked_days
          - 'actual_working_days': (Basic / working_days_in_period) * worked_days
        """
        basic = to_decimal(basic_salary)
        if worked_days <= 0:
            return Decimal("0.00")

        if method == "actual_calendar_days":
            divisor = Decimal(str(max(1, calendar_days)))
        elif method == "actual_working_days":
            divisor = Decimal(str(max(1, working_days_in_period)))
        else:  # fixed_divisor default
            divisor = self.working_days_divisor

        prorated = (basic / divisor) * Decimal(str(worked_days))
        return round_currency(prorated)
