"""
Sri Lankan EPF and ETF Statutory Calculation Engine.
Strictly conforms to Sri Lankan Labour Laws and ETF Board Guidelines:
- EPF Employee Contribution: 8% (Deducted from employee)
- EPF Employer Contribution: 12% (Paid by company, NOT deducted from employee)
- ETF Employer Contribution: 3% (Paid by company, NOT deducted from employee)
- Total EPF = Employee EPF (8%) + Employer EPF (12%) = 20%
- Separate EPF and ETF contribution bases (configurable earnings mapping)
- Statutory monthly calendar allocation (splits custom payroll periods across calendar months)
"""

from decimal import Decimal
from typing import Dict, Any, List, Optional
from datetime import date
from .salary_engine import to_decimal, round_currency


class StatutoryEngine:
    def __init__(
        self,
        epf_employee_rate: Decimal = Decimal("0.08"),
        epf_employer_rate: Decimal = Decimal("0.12"),
        etf_employer_rate: Decimal = Decimal("0.03")
    ):
        self.epf_employee_rate = to_decimal(epf_employee_rate)
        self.epf_employer_rate = to_decimal(epf_employer_rate)
        self.etf_employer_rate = to_decimal(etf_employer_rate)

    def calculate_statutory_contributions(
        self,
        epf_applicable_earnings: Decimal,
        etf_applicable_earnings: Optional[Decimal] = None
    ) -> Dict[str, Decimal]:
        """
        Calculate EPF and ETF statutory contributions.
        EPF Employee (8%) is deducted from employee salary.
        EPF Employer (12%) and ETF Employer (3%) are paid by employer.
        """
        epf_base = to_decimal(epf_applicable_earnings)
        etf_base = to_decimal(etf_applicable_earnings if etf_applicable_earnings is not None else epf_applicable_earnings)

        # EPF Employee (8%)
        epf_employee = round_currency(epf_base * self.epf_employee_rate)

        # EPF Employer (12%)
        epf_employer = round_currency(epf_base * self.epf_employer_rate)

        # Total EPF (20%)
        total_epf = epf_employee + epf_employer

        # ETF Employer (3%)
        etf_employer = round_currency(etf_base * self.etf_employer_rate)

        # Total Employer Statutory Cost
        total_employer_statutory = epf_employer + etf_employer

        return {
            "epf_base": round_currency(epf_base),
            "etf_base": round_currency(etf_base),
            "epf_employee": epf_employee,
            "epf_employer": epf_employer,
            "total_epf": total_epf,
            "etf_employer": etf_employer,
            "total_employer_statutory": total_employer_statutory,
            "employee_etf_deduction": Decimal("0.00")  # Explicitly 0.00
        }

    @staticmethod
    def split_earnings_by_calendar_month(
        start_date: date,
        end_date: date,
        total_earnings: Decimal
    ) -> List[Dict[str, Any]]:
        """
        Splits custom payroll periods into calendar contribution months.
        Example: Period 10 May 2026 to 10 June 2026
        - May 2026: 10 May to 31 May (22 days)
        - June 2026: 01 June to 10 June (10 days)
        Calculates exact proportional statutory earnings for each contribution month.
        """
        earnings = to_decimal(total_earnings)
        total_days = (end_date - start_date).days + 1
        if total_days <= 0:
            return []

        daily_rate = earnings / Decimal(str(total_days))

        splits = []
        curr = start_date
        while curr <= end_date:
            year = curr.year
            month = curr.month

            # Find end of this calendar month or period end
            import calendar
            last_day_of_month = calendar.monthrange(year, month)[1]
            month_end = date(year, month, last_day_of_month)
            segment_end = min(month_end, end_date)

            days_in_month = (segment_end - curr).days + 1
            month_earnings = round_currency(daily_rate * Decimal(str(days_in_month)))

            splits.append({
                "contribution_month": f"{year}-{month:02d}",
                "month_name": curr.strftime("%B %Y"),
                "days": days_in_month,
                "allocated_earnings": month_earnings,
                "epf_employee": round_currency(month_earnings * Decimal("0.08")),
                "epf_employer": round_currency(month_earnings * Decimal("0.12")),
                "etf_employer": round_currency(month_earnings * Decimal("0.03"))
            })

            curr = segment_end + date.resolution  # next day

        return splits
