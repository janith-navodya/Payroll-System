"""
Statutory EPF and ETF Calculation Engine.
Configurable statutory and custom contributions according to Sri Lankan Labour laws:
- Employee EPF: Configurable (Default 8.0%) - Deducted from employee.
- Employer EPF: Configurable (Default 12.0%) - Paid by employer.
- Employer ETF: Configurable (Default 3.0%) - Paid by employer (NEVER deducted from employee).
- Custom configuration support: Custom rates or custom contribution arrangements
  (e.g., custom ETF 8% employee-side, ETF 12% employer-side, EPF 3%), clearly labeled.
"""

from decimal import Decimal
from typing import Dict, Any, Union
from .salary_engine import to_decimal, round_currency

class StatutoryEngine:
    def __init__(
        self,
        employee_epf_rate: Union[Decimal, float] = Decimal("0.08"),
        employer_epf_rate: Union[Decimal, float] = Decimal("0.12"),
        employer_etf_rate: Union[Decimal, float] = Decimal("0.03"),
        is_custom_mode: bool = False,
        custom_employee_etf_rate: Union[Decimal, float] = Decimal("0.08"),
        custom_employer_etf_rate: Union[Decimal, float] = Decimal("0.12"),
        custom_epf_rate: Union[Decimal, float] = Decimal("0.03")
    ):
        self.employee_epf_rate = to_decimal(employee_epf_rate)
        self.employer_epf_rate = to_decimal(employer_epf_rate)
        self.employer_etf_rate = to_decimal(employer_etf_rate)
        self.is_custom_mode = is_custom_mode
        self.custom_employee_etf_rate = to_decimal(custom_employee_etf_rate)
        self.custom_employer_etf_rate = to_decimal(custom_employer_etf_rate)
        self.custom_epf_rate = to_decimal(custom_epf_rate)

    def calculate_contributions(
        self,
        epf_base_salary: Union[Decimal, float, int],
        etf_base_salary: Union[Decimal, float, int, None] = None
    ) -> Dict[str, Any]:
        """
        Calculate employee-side deduction and employer-side contributions.
        Guarantees that Employer EPF and Employer ETF are NEVER deducted from employee net salary.
        """
        base_epf = to_decimal(epf_base_salary)
        base_etf = to_decimal(etf_base_salary if etf_base_salary is not None else epf_base_salary)

        if not self.is_custom_mode:
            # Standard Statutory Mode
            emp_epf = round_currency(base_epf * self.employee_epf_rate)
            empr_epf = round_currency(base_epf * self.employer_epf_rate)
            empr_etf = round_currency(base_etf * self.employer_etf_rate)
            
            total_contributions = emp_epf + empr_epf + empr_etf

            return {
                "mode": "standard_statutory",
                "label": "Sri Lanka Statutory EPF/ETF",
                "epf_base": round_currency(base_epf),
                "etf_base": round_currency(base_etf),
                "employee_epf_rate": self.employee_epf_rate,
                "employee_epf": emp_epf,
                "employer_epf_rate": self.employer_epf_rate,
                "employer_epf": empr_epf,
                "employer_etf_rate": self.employer_etf_rate,
                "employer_etf": empr_etf,
                "total_employer_contributions": empr_epf + empr_etf,
                "total_contributions": total_contributions,
                "employee_side_deduction": emp_epf  # Only Employee EPF is deducted
            }
        else:
            # Custom Arrangement Mode
            emp_etf_ded = round_currency(base_etf * self.custom_employee_etf_rate)
            empr_etf_amt = round_currency(base_etf * self.custom_employer_etf_rate)
            empr_epf_amt = round_currency(base_epf * self.custom_epf_rate)
            
            total_contributions = emp_etf_ded + empr_etf_amt + empr_epf_amt

            return {
                "mode": "custom_arrangement",
                "label": "Custom Institution EPF/ETF Arrangement",
                "epf_base": round_currency(base_epf),
                "etf_base": round_currency(base_etf),
                "employee_epf_rate": self.custom_employee_etf_rate,
                "employee_epf": emp_etf_ded, # Custom employee side deduction
                "employer_epf_rate": self.custom_employer_etf_rate,
                "employer_epf": empr_etf_amt,
                "employer_etf_rate": self.custom_epf_rate,
                "employer_etf": empr_epf_amt,
                "total_employer_contributions": empr_etf_amt + empr_epf_amt,
                "total_contributions": total_contributions,
                "employee_side_deduction": emp_etf_ded
            }
