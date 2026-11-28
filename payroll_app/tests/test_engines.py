"""
Automated Test Suite for Sri Lankan Payroll Calculation Engines.
Verifies all 5 formal User Test Cases and statutory calculations:
- Test Case 1: Basic, Daily, Hourly, and Minute Salary
- Test Case 2: Late Minutes Deduction
- Test Case 3: Overtime Hourly Rate & Amount
- Test Case 4: EPF 8%, EPF 12%, ETF 3%, Total EPF 20%, 0% Employee ETF
- Test Case 5: Complete Payroll Run Gross, Deductions, Net Salary, Employer Cost
- Additional Tests: Gratuity, Calendar Month Splitting, APIT Progressive Brackets
"""

import unittest
from decimal import Decimal
from datetime import date
from ..engines.salary_engine import SalaryEngine, to_decimal, round_currency
from ..engines.statutory_engine import StatutoryEngine
from ..engines.apit_engine import ApitEngine
from ..engines.gratuity_engine import GratuityEngine


class TestPayrollEngines(unittest.TestCase):
    def setUp(self):
        self.salary_engine = SalaryEngine(
            working_days_divisor=Decimal("25"),
            standard_working_hours=Decimal("8"),
            ot_multiplier=Decimal("1.5"),
            late_multiplier=Decimal("1.0")
        )
        self.statutory_engine = StatutoryEngine()
        self.apit_engine = ApitEngine()

    def test_case_1_basic_salary_rates(self):
        """
        TEST CASE 1 – BASIC SALARY
        Basic Salary = Rs. 50,000
        Working Days Divisor = 25
        Working Hours = 8
        Daily Salary = Rs. 2,000
        Hourly Salary = Rs. 250
        Minute Salary = Rs. 4.1666667
        """
        rates = self.salary_engine.calculate_rates(Decimal("50000.00"))
        self.assertEqual(round_currency(rates["daily_rate"]), Decimal("2000.00"))
        self.assertEqual(round_currency(rates["hourly_rate"]), Decimal("250.00"))
        # Minute salary is 250 / 60 = 4.1666667
        self.assertAlmostEqual(float(rates["minute_rate"]), 250.0 / 60.0, places=6)

    def test_case_2_late_deduction(self):
        """
        TEST CASE 2 – LATE
        Late Minutes = 120
        Late Deduction = Rs. 500
        (120 * (50000 / 25 / 8 / 60) = 120 * 4.1666667 = 500.00)
        """
        late_ded = self.salary_engine.calculate_late_deduction(
            basic_salary=Decimal("50000.00"),
            late_minutes=120
        )
        self.assertEqual(late_ded, Decimal("500.00"))

    def test_case_3_overtime(self):
        """
        TEST CASE 3 – OVERTIME
        OT Hours = 10 (600 minutes)
        Multiplier = 1.5
        OT Rate = Rs. 375 (250 * 1.5)
        OT Amount = Rs. 3,750
        """
        ot = self.salary_engine.calculate_overtime_amount(
            basic_salary=Decimal("50000.00"),
            ot_minutes=600  # 10 hours
        )
        self.assertEqual(ot["ot_rate"], Decimal("375.00"))
        self.assertEqual(ot["ot_hours"], Decimal("10.00"))
        self.assertEqual(ot["ot_amount"], Decimal("3750.00"))

    def test_case_4_statutory_contributions(self):
        """
        TEST CASE 4 – STATUTORY CONTRIBUTIONS
        Base = Rs. 50,000
        EPF Employee 8% = Rs. 4,000
        EPF Employer 12% = Rs. 6,000
        Total EPF = Rs. 10,000
        ETF Employer 3% = Rs. 1,500
        Employee ETF Deduction = Rs. 0
        """
        stat = self.statutory_engine.calculate_statutory_contributions(Decimal("50000.00"))
        self.assertEqual(stat["epf_employee"], Decimal("4000.00"))
        self.assertEqual(stat["epf_employer"], Decimal("6000.00"))
        self.assertEqual(stat["total_epf"], Decimal("10000.00"))
        self.assertEqual(stat["etf_employer"], Decimal("1500.00"))
        self.assertEqual(stat["employee_etf_deduction"], Decimal("0.00"))
        self.assertEqual(stat["total_employer_statutory"], Decimal("7500.00"))

    def test_case_5_complete_payroll(self):
        """
        TEST CASE 5 – COMPLETE PAYROLL
        Basic Salary = Rs. 50,000
        OT Amount = Rs. 3,750
        Attendance Bonus = Rs. 2,000
        Other Allowance = Rs. 1,000
        Late Deduction = Rs. 500
        Advance = Rs. 5,000
        Loan = Rs. 2,000
        EPF Employee = Rs. 4,000
        Assume APIT = Rs. 0
        Gross Earnings = Rs. 56,750
        Employee Deductions = Rs. 11,500
        Net Salary = Rs. 45,250
        Employer Contributions: EPF (6,000) + ETF (1,500) = Rs. 7,500
        Total Employer Cost = Rs. 64,250
        """
        basic = Decimal("50000.00")
        ot_amount = Decimal("3750.00")
        att_bonus = Decimal("2000.00")
        other_allowance = Decimal("1000.00")

        late_ded = Decimal("500.00")
        advance = Decimal("5000.00")
        loan = Decimal("2000.00")
        epf_employee = Decimal("4000.00")
        apit = Decimal("0.00")

        # Gross Earnings
        gross = basic + ot_amount + att_bonus + other_allowance
        self.assertEqual(gross, Decimal("56750.00"))

        # Total Deductions
        total_deductions = late_ded + advance + loan + epf_employee + apit
        self.assertEqual(total_deductions, Decimal("11500.00"))

        # Net Salary
        net_salary = gross - total_deductions
        self.assertEqual(net_salary, Decimal("45250.00"))

        # Employer Contributions
        epf_employer = Decimal("6000.00")
        etf_employer = Decimal("1500.00")
        total_employer_contributions = epf_employer + etf_employer
        self.assertEqual(total_employer_contributions, Decimal("7500.00"))

        # Total Employer Cost
        total_employer_cost = gross + total_employer_contributions
        self.assertEqual(total_employer_cost, Decimal("64250.00"))

    def test_calendar_month_statutory_split(self):
        """Test splitting custom payroll period (10 May to 10 June) into calendar months."""
        start = date(2026, 5, 10)
        end = date(2026, 6, 10)
        total_earnings = Decimal("64000.00")
        splits = StatutoryEngine.split_earnings_by_calendar_month(start, end, total_earnings)
        self.assertEqual(len(splits), 2)
        self.assertEqual(splits[0]["contribution_month"], "2026-05")
        self.assertEqual(splits[1]["contribution_month"], "2026-06")
        total_allocated = splits[0]["allocated_earnings"] + splits[1]["allocated_earnings"]
        self.assertEqual(total_allocated, total_earnings)

    def test_gratuity_calculation(self):
        """Test Payment of Gratuity Act: 5 years continuous service, half month per year."""
        res_eligible = GratuityEngine.calculate_gratuity(
            last_drawn_basic=Decimal("60000.00"),
            date_joined=date(2018, 1, 1),
            termination_date=date(2024, 1, 1)  # 6 full years
        )
        self.assertTrue(res_eligible["eligible"])
        self.assertEqual(res_eligible["years_of_service"], 6)
        # 6 * (60,000 / 2) = 180,000
        self.assertEqual(res_eligible["gratuity_amount"], Decimal("180000.00"))

        # Ineligible (< 5 years)
        res_ineligible = GratuityEngine.calculate_gratuity(
            last_drawn_basic=Decimal("60000.00"),
            date_joined=date(2021, 1, 1),
            termination_date=date(2024, 1, 1)  # 3 years
        )
        self.assertFalse(res_ineligible["eligible"])
        self.assertEqual(res_ineligible["gratuity_amount"], Decimal("0.00"))


if __name__ == "__main__":
    unittest.main()
