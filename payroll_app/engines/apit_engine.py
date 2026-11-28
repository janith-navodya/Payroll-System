"""
Sri Lanka Inland Revenue Department (IRD) APIT Tax Calculation Engine.
Calculates Advance Personal Income Tax (APIT) based on progressive tax brackets
and personal tax reliefs. Supports monthly and annual cumulative calculations.

Standard Monthly Tax Table (Inland Revenue Act):
- Tax Relief (Exempt): First LKR 100,000 / month (0%)
- Next LKR 41,667: 6%
- Next LKR 41,667: 12%
- Next LKR 41,667: 18%
- Next LKR 41,667: 24%
- Next LKR 41,667: 30%
- Balance exceeding LKR 308,335: 36%
"""

from decimal import Decimal
from typing import Dict, Any, List, Optional
from .salary_engine import to_decimal, round_currency


DEFAULT_MONTHLY_BRACKETS = [
    {"limit": Decimal("100000.00"), "rate": Decimal("0.00")},  # Monthly Personal Relief
    {"limit": Decimal("41666.67"), "rate": Decimal("0.06")},   # 6%
    {"limit": Decimal("41666.67"), "rate": Decimal("0.12")},   # 12%
    {"limit": Decimal("41666.67"), "rate": Decimal("0.18")},   # 18%
    {"limit": Decimal("41666.67"), "rate": Decimal("0.24")},   # 24%
    {"limit": Decimal("41666.67"), "rate": Decimal("0.30")},   # 30%
]
DEFAULT_MAX_RATE = Decimal("0.36")  # 36% for balance


class ApitEngine:
    def __init__(
        self,
        brackets: Optional[List[Dict[str, Decimal]]] = None,
        max_rate: Optional[Decimal] = None
    ):
        self.brackets = brackets if brackets is not None else DEFAULT_MONTHLY_BRACKETS
        self.max_rate = to_decimal(max_rate) if max_rate is not None else DEFAULT_MAX_RATE

    def calculate_monthly_tax(
        self,
        taxable_earnings: Decimal,
        is_secondary_employment: bool = False
    ) -> Dict[str, Any]:
        """
        Calculate APIT for monthly employment income.
        If secondary employment without declaration, taxed at flat top rate or standard secondary rate.
        """
        gross = to_decimal(taxable_earnings)
        if gross <= 0:
            return {
                "taxable_income": Decimal("0.00"),
                "apit_tax": Decimal("0.00"),
                "effective_rate": Decimal("0.00"),
                "bracket_breakdown": []
            }

        # Secondary employment without primary relief
        if is_secondary_employment:
            # Under IRD guidelines, secondary employment is taxed at standard flat rate (e.g. 20% or 30%)
            tax = round_currency(gross * Decimal("0.20"))
            return {
                "taxable_income": round_currency(gross),
                "apit_tax": tax,
                "effective_rate": Decimal("20.00"),
                "bracket_breakdown": [{"slab": "Secondary Employment Flat Rate (20%)", "tax": tax}]
            }

        remaining = gross
        total_tax = Decimal("0.00")
        breakdown = []

        for i, b in enumerate(self.brackets):
            limit = b["limit"]
            rate = b["rate"]
            taxable_in_slab = min(remaining, limit)

            if taxable_in_slab > 0:
                tax_in_slab = taxable_in_slab * rate
                total_tax += tax_in_slab
                breakdown.append({
                    "slab": f"Slab {i+1} (Rate {rate*100:.1f}%)",
                    "taxable_amount": round_currency(taxable_in_slab),
                    "tax": round_currency(tax_in_slab)
                })
                remaining -= taxable_in_slab

            if remaining <= 0:
                break

        # Any amount remaining above all brackets
        if remaining > 0:
            tax_in_slab = remaining * self.max_rate
            total_tax += tax_in_slab
            breakdown.append({
                "slab": f"Balance exceeding threshold (Rate {self.max_rate*100:.1f}%)",
                "taxable_amount": round_currency(remaining),
                "tax": round_currency(tax_in_slab)
            })

        final_tax = round_currency(total_tax)
        effective_rate = round_currency((final_tax / gross) * Decimal("100")) if gross > 0 else Decimal("0.00")

        return {
            "taxable_income": round_currency(gross),
            "apit_tax": final_tax,
            "effective_rate": effective_rate,
            "bracket_breakdown": breakdown
        }
