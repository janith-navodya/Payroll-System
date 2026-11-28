"""
Sri Lankan Payment of Gratuity Calculation Engine.
Strictly conforms to Payment of Gratuity Act No. 12 of 1983 (Sri Lanka):
- Eligibility: Completed minimum 5 years of continuous service.
- Establishment criteria: 15 or more employees.
- Calculation: Half (1/2) a month's basic salary for each completed year of service.
  Formula: Gratuity = (Last Drawn Basic Salary / 2) * Completed Years of Service.
"""

from decimal import Decimal
from typing import Dict, Any
from datetime import date
from .salary_engine import to_decimal, round_currency


class GratuityEngine:
    MINIMUM_YEARS_ELIGIBILITY = 5

    @classmethod
    def calculate_gratuity(
        cls,
        last_drawn_basic: Decimal,
        date_joined: date,
        termination_date: date,
        is_piece_rated: bool = False
    ) -> Dict[str, Any]:
        """
        Calculate statutory gratuity for employee separation.
        """
        basic = to_decimal(last_drawn_basic)
        if termination_date < date_joined:
            return {
                "eligible": False,
                "years_of_service": 0,
                "months_of_service": 0,
                "gratuity_amount": Decimal("0.00"),
                "reason": "Termination date is prior to joined date."
            }

        # Calculate exact years of service
        total_days = (termination_date - date_joined).days
        years = total_days // 365
        remaining_days = total_days % 365
        months = remaining_days // 30

        # Eligibility check
        if years < cls.MINIMUM_YEARS_ELIGIBILITY:
            return {
                "eligible": False,
                "years_of_service": years,
                "months_of_service": months,
                "gratuity_amount": Decimal("0.00"),
                "reason": f"Service ({years} yrs) is less than the statutory 5 years requirement."
            }

        # Gratuity computation: Half month's salary per year
        if is_piece_rated:
            # 14 days' wages per year of service for daily/piece-rated
            daily_rate = basic / Decimal("25")
            amount = Decimal(str(years)) * Decimal("14") * daily_rate
        else:
            # 1/2 month last drawn basic per year
            monthly_half = basic / Decimal("2")
            amount = monthly_half * Decimal(str(years))

        return {
            "eligible": True,
            "years_of_service": years,
            "months_of_service": months,
            "last_drawn_basic": round_currency(basic),
            "gratuity_amount": round_currency(amount),
            "reason": f"Statutory gratuity calculated for {years} completed years of service."
        }
