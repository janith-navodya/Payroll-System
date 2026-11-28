"""
Payroll Processing Wizard and Orchestration Service.
Executes the 15-stage payroll calculation pipeline:
1. Period Validation & Configuration
2. Active Employee Retrieval
3. Attendance Summarization (Days present, absent, late minutes, OT minutes)
4. Leave Verification (Paid leave, unpaid / no-pay days)
5. Overtime Calculation (Normal OT, Holiday OT)
6. Earnings & Allowances Compilation
7. Deductions Compilation (No pay, late, early departure, manual)
8. Loans & Advances Deduction (Instalments, auto balance caps)
9. EPF Calculation (Employee 8%, Employer 12% on mapped statutory earnings)
10. ETF Calculation (Employer 3% on mapped statutory earnings, 0% employee deduction)
11. APIT Tax Calculation (Inland Revenue progressive brackets)
12. Net Salary Calculation (Gross - Employee Deductions)
13. Approval Workflow
14. Finalization & Snapshot Locking
15. Reporting & Bank Integration

Follows all Sri Lankan statutory rules with exact precision.
"""

from decimal import Decimal
from typing import List, Dict, Any, Optional
from datetime import date, datetime
from ..database.connection import DatabaseManager
from ..engines.salary_engine import SalaryEngine, to_decimal, round_currency
from ..engines.statutory_engine import StatutoryEngine
from ..engines.apit_engine import ApitEngine
from ..services.loan_service import LoanService
from ..core.audit import AuditService


class PayrollService:
    @staticmethod
    def create_payroll_period(
        name: str,
        start_date: date,
        end_date: date,
        working_days_divisor: int = 25,
        standard_hours: float = 8.0,
        ot_multiplier: float = 1.5,
        late_multiplier: float = 1.0,
        grace_period_minutes: int = 5,
        proration_method: str = "fixed_divisor"
    ) -> int:
        """Create a new flexible payroll period."""
        sql = """
            INSERT INTO payroll_periods (
                name, start_date, end_date, working_days_divisor, standard_working_hours,
                ot_multiplier, late_deduction_multiplier, grace_period_minutes, proration_method, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Draft')
        """
        period_id = DatabaseManager.execute_insert(
            sql,
            (name, str(start_date), str(end_date), working_days_divisor, standard_hours, ot_multiplier, late_multiplier, grace_period_minutes, proration_method)
        )
        AuditService.log("CREATE_PERIOD", "payroll_periods", period_id, None, {"name": name, "start": str(start_date), "end": str(end_date)})
        return period_id

    @staticmethod
    def get_payroll_periods() -> List[Dict[str, Any]]:
        return DatabaseManager.execute_query("SELECT * FROM payroll_periods ORDER BY start_date DESC")

    @staticmethod
    def calculate_payroll_run(period_id: int, user_name: str = "System") -> int:
        """
        Execute full payroll calculation for the given period.
        Creates or updates a payroll_run and its payroll_details.
        """
        # Fetch period details
        period_rows = DatabaseManager.execute_query("SELECT * FROM payroll_periods WHERE id = ?", (period_id,))
        if not period_rows:
            raise ValueError(f"Payroll period {period_id} not found.")
        period = period_rows[0]

        if period["is_locked"]:
            raise ValueError("This payroll period is locked and cannot be recalculated without being reopened.")

        start_date = period["start_date"]
        end_date = period["end_date"]
        divisor = Decimal(str(period["working_days_divisor"]))
        std_hours = Decimal(str(period["standard_working_hours"]))
        ot_mult = Decimal(str(period["ot_multiplier"]))
        late_mult = Decimal(str(period["late_deduction_multiplier"]))
        proration_method = period.get("proration_method", "fixed_divisor")

        # Initialize engines
        salary_engine = SalaryEngine(
            working_days_divisor=divisor,
            standard_working_hours=std_hours,
            ot_multiplier=ot_mult,
            late_multiplier=late_mult
        )
        statutory_engine = StatutoryEngine()
        apit_engine = ApitEngine()

        # Fetch active employees
        employees = DatabaseManager.execute_query(
            "SELECT * FROM employees WHERE employment_status = 'Active' ORDER BY id ASC"
        )

        # Check existing run or create new
        existing_runs = DatabaseManager.execute_query("SELECT id FROM payroll_runs WHERE period_id = ?", (period_id,))
        if existing_runs:
            run_id = existing_runs[0]["id"]
            # Clear previous draft details
            DatabaseManager.execute_non_query("DELETE FROM payroll_details WHERE run_id = ?", (run_id,))
        else:
            run_id = DatabaseManager.execute_insert(
                "INSERT INTO payroll_runs (period_id, run_date, status, created_by) VALUES (?, ?, 'Calculated', ?)",
                (period_id, str(date.today()), user_name)
            )

        # Running totals for payroll_runs summary
        total_basic_sum = Decimal("0.00")
        total_ot_sum = Decimal("0.00")
        total_bonuses_sum = Decimal("0.00")
        total_allowances_sum = Decimal("0.00")
        total_gross_sum = Decimal("0.00")
        total_late_sum = Decimal("0.00")
        total_loans_sum = Decimal("0.00")
        total_advances_sum = Decimal("0.00")
        total_epf_emp_sum = Decimal("0.00")
        total_apit_sum = Decimal("0.00")
        total_emp_deductions_sum = Decimal("0.00")
        total_net_sum = Decimal("0.00")
        total_epf_empr_sum = Decimal("0.00")
        total_etf_empr_sum = Decimal("0.00")
        total_empr_stat_sum = Decimal("0.00")
        total_empr_cost_sum = Decimal("0.00")

        for emp in employees:
            emp_id = emp["id"]
            basic_sal = to_decimal(emp["basic_salary"])

            # 1. Attendance Summary for Period
            att_sql = """
                SELECT
                    COUNT(CASE WHEN attendance_status IN ('Present', 'Half Day') THEN 1 END) as present_days,
                    COUNT(CASE WHEN attendance_status = 'Absent' THEN 1 END) as absent_days,
                    COUNT(CASE WHEN attendance_status LIKE '%Leave%' THEN 1 END) as leave_days,
                    COALESCE(SUM(late_minutes), 0) as total_late_minutes,
                    COALESCE(SUM(ot_minutes), 0) as total_normal_ot_minutes,
                    COALESCE(SUM(holiday_ot_minutes), 0) as total_holiday_ot_minutes
                FROM attendance
                WHERE employee_id = ? AND attendance_date BETWEEN ? AND ?
            """
            att_res = DatabaseManager.execute_query(att_sql, (emp_id, start_date, end_date))
            att = att_res[0] if att_res else {
                "present_days": 25, "absent_days": 0, "leave_days": 0,
                "total_late_minutes": 0, "total_normal_ot_minutes": 0, "total_holiday_ot_minutes": 0
            }

            present_days = int(att["present_days"])
            absent_days = int(att["absent_days"])
            leave_days = int(att["leave_days"])
            late_mins = int(att["total_late_minutes"])
            normal_ot_mins = int(att["total_normal_ot_minutes"])
            holiday_ot_mins = int(att["total_holiday_ot_minutes"])
            total_ot_mins = normal_ot_mins + holiday_ot_mins

            # 2. Proration (if joined mid-period)
            date_joined = str(emp["date_joined"])
            prorated_basic = basic_sal
            if date_joined > start_date:
                # Calculate mid-period joining proration
                prorated_basic = salary_engine.calculate_prorated_basic(
                    basic_salary=basic_sal,
                    method=proration_method,
                    worked_days=present_days
                )

            # 3. Late Deduction
            late_amount = salary_engine.calculate_late_deduction(basic_sal, late_mins)

            # 4. Overtime Amount (Formula: (OT Mins / 60) * (Hourly Rate * 1.5))
            ot_info = salary_engine.calculate_overtime_amount(basic_sal, total_ot_mins)
            ot_amount = ot_info["ot_amount"]
            ot_hours = ot_info["ot_hours"]
            ot_rate = ot_info["ot_rate"]

            # 5. Bonuses & Allowances from records
            bonus_sql = """
                SELECT
                    COALESCE(SUM(CASE WHEN category_name = 'Attendance Bonus' THEN amount ELSE 0 END), 0) as att_bonus,
                    COALESCE(SUM(CASE WHEN category_name != 'Attendance Bonus' AND category_name NOT LIKE '%Allowance' THEN amount ELSE 0 END), 0) as other_bonus,
                    COALESCE(SUM(CASE WHEN category_name LIKE '%Allowance' THEN amount ELSE 0 END), 0) as allowance_amount
                FROM employee_bonuses
                WHERE employee_id = ? AND (period_id = ? OR bonus_date BETWEEN ? AND ?)
            """
            bonus_res = DatabaseManager.execute_query(bonus_sql, (emp_id, period_id, start_date, end_date))
            att_bonus = to_decimal(bonus_res[0]["att_bonus"]) if bonus_res else Decimal("0.00")
            other_bonus = to_decimal(bonus_res[0]["other_bonus"]) if bonus_res else Decimal("0.00")
            allowances = to_decimal(bonus_res[0]["allowance_amount"]) if bonus_res else Decimal("0.00")

            # 6. Deductions (Loans, Advances, No-Pay, Other)
            loan_deduct, loan_ids = LoanService.get_scheduled_deduction_for_payroll(emp_id, "Loan")
            adv_deduct, adv_ids = LoanService.get_scheduled_deduction_for_payroll(emp_id, "Salary Advance")

            # Other manual deductions
            other_ded_sql = """
                SELECT COALESCE(SUM(amount), 0) as total_other_ded
                FROM employee_deductions
                WHERE employee_id = ? AND (period_id = ? OR deduction_date BETWEEN ? AND ?)
            """
            other_ded_res = DatabaseManager.execute_query(other_ded_sql, (emp_id, period_id, start_date, end_date))
            other_deductions = to_decimal(other_ded_res[0]["total_other_ded"]) if other_ded_res else Decimal("0.00")

            # No-pay deduction
            rates = salary_engine.calculate_rates(basic_sal)
            no_pay_deduction = round_currency(rates["daily_rate"] * Decimal(str(absent_days))) if absent_days > 0 else Decimal("0.00")

            # 7. Statutory Earnings Base
            # Basic + fixed allowances (following EPF/ETF mapping)
            epf_base = prorated_basic  # Default standard base
            etf_base = prorated_basic

            # 8. Statutory Calculations
            stat = statutory_engine.calculate_statutory_contributions(epf_base, etf_base)
            epf_employee = stat["epf_employee"]
            epf_employer = stat["epf_employer"]
            etf_employer = stat["etf_employer"]
            total_employer_contrib = stat["total_employer_statutory"]

            # 9. Gross Earnings
            # Formula: Basic + OT + Bonuses + Allowances
            gross_earnings = round_currency(prorated_basic + ot_amount + att_bonus + other_bonus + allowances)

            # 10. APIT Tax
            tax_status = emp.get("apit_tax_status", "Primary")
            is_secondary = (tax_status == "Secondary")
            apit_res = apit_engine.calculate_monthly_tax(gross_earnings, is_secondary_employment=is_secondary)
            apit_tax = apit_res["apit_tax"] if tax_status != "Exempt" else Decimal("0.00")

            # 11. Total Employee Deductions
            # Formula: EPF Employee + Late + Advance + Loan + No Pay + Other + APIT
            total_employee_deductions = round_currency(
                epf_employee + late_amount + adv_deduct + loan_deduct + no_pay_deduction + other_deductions + apit_tax
            )

            # 12. Net Salary
            net_salary = round_currency(gross_earnings - total_employee_deductions)

            # 13. Total Employer Cost
            total_employer_cost = round_currency(gross_earnings + total_employer_contrib)

            # Insert detail row
            sql_det = """
                INSERT INTO payroll_details (
                    run_id, employee_id, basic_salary, prorated_basic, present_days,
                    absent_days, leave_days, late_minutes, late_amount, normal_ot_minutes,
                    holiday_ot_minutes, ot_hours, ot_rate, ot_amount, attendance_bonus,
                    other_bonuses, allowances, advance_deduction, loan_deduction, no_pay_deduction,
                    other_deductions, epf_base, etf_base, epf_employee, apit_tax,
                    total_employee_deductions, gross_earnings, net_salary, epf_employer,
                    etf_employer, total_employer_contributions, total_employer_cost
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            det_params = (
                run_id, emp_id, float(basic_sal), float(prorated_basic), present_days,
                absent_days, leave_days, late_mins, float(late_amount), normal_ot_mins,
                holiday_ot_mins, float(ot_hours), float(ot_rate), float(ot_amount), float(att_bonus),
                float(other_bonus), float(allowances), float(adv_deduct), float(loan_deduct), float(no_pay_deduction),
                float(other_deductions), float(epf_base), float(etf_base), float(epf_employee), float(apit_tax),
                float(total_employee_deductions), float(gross_earnings), float(net_salary), float(epf_employer),
                float(etf_employer), float(total_employer_contrib), float(total_employer_cost)
            )
            DatabaseManager.execute_insert(sql_det, det_params)

            # Accumulate totals
            total_basic_sum += basic_sal
            total_ot_sum += ot_amount
            total_bonuses_sum += (att_bonus + other_bonus)
            total_allowances_sum += allowances
            total_gross_sum += gross_earnings
            total_late_sum += late_amount
            total_loans_sum += loan_deduct
            total_advances_sum += adv_deduct
            total_epf_emp_sum += epf_employee
            total_apit_sum += apit_tax
            total_emp_deductions_sum += total_employee_deductions
            total_net_sum += net_salary
            total_epf_empr_sum += epf_employer
            total_etf_empr_sum += etf_employer
            total_empr_stat_sum += total_employer_contrib
            total_empr_cost_sum += total_employer_cost

        # Update summary in payroll_runs
        upd_run = """
            UPDATE payroll_runs SET
                total_employees = ?, total_basic = ?, total_ot = ?, total_bonuses = ?,
                total_allowances = ?, total_gross = ?, total_late_deductions = ?, total_loans = ?,
                total_advances = ?, total_epf_employee = ?, total_apit = ?, total_employee_deductions = ?,
                total_net = ?, total_epf_employer = ?, total_etf_employer = ?, total_employer_statutory = ?,
                total_employer_cost = ?, status = 'Calculated'
            WHERE id = ?
        """
        DatabaseManager.execute_non_query(
            upd_run,
            (
                len(employees), float(total_basic_sum), float(total_ot_sum), float(total_bonuses_sum),
                float(total_allowances_sum), float(total_gross_sum), float(total_late_sum), float(total_loans_sum),
                float(total_advances_sum), float(total_epf_emp_sum), float(total_apit_sum), float(total_emp_deductions_sum),
                float(total_net_sum), float(total_epf_empr_sum), float(total_etf_empr_sum), float(total_empr_stat_sum),
                float(total_empr_cost_sum), run_id
            )
        )
        DatabaseManager.execute_non_query(
            "UPDATE payroll_periods SET status = 'Calculated' WHERE id = ?",
            (period_id,)
        )

        AuditService.log("CALCULATE_PAYROLL", "payroll_runs", run_id, None, {"period_id": period_id, "employees": len(employees)})
        return run_id

    @staticmethod
    def approve_payroll(run_id: int, user_name: str, notes: str = ""):
        """Approve calculated payroll run."""
        DatabaseManager.execute_non_query(
            "UPDATE payroll_runs SET status = 'Approved', approved_by = ?, approved_at = CURRENT_TIMESTAMP WHERE id = ?",
            (user_name, run_id)
        )
        AuditService.log("APPROVE_PAYROLL", "payroll_runs", run_id, "Calculated", "Approved", notes)

    @classmethod
    def process_payroll(cls, period_id: int, user_name: str = "System") -> int:
        """Alias for calculate_payroll_run."""
        return cls.calculate_payroll_run(period_id, user_name)

    @staticmethod
    def reopen_payroll_period(period_id: int, user_name: str = "System"):
        """Reopen a finalized payroll period for recalculation."""
        DatabaseManager.execute_non_query(
            "UPDATE payroll_periods SET status = 'Calculated', is_locked = 0, locked_at = NULL, locked_by = NULL WHERE id = ?",
            (period_id,)
        )
        DatabaseManager.execute_non_query(
            "UPDATE payroll_runs SET status = 'Calculated', is_locked = 0 WHERE period_id = ?",
            (period_id,)
        )
        AuditService.log("REOPEN_PAYROLL_PERIOD", "payroll_periods", period_id, "Finalized", "Calculated")

    @classmethod
    def finalize_payroll(cls, run_id_or_period_id: int, user_name: str = "System"):
        """
        Finalize and lock payroll. Supports either run_id or period_id.
        - Freezes period from accidental recalculation
        - Settles loan instalments in employee loan balances
        - Generates bank payment queue
        """
        # Determine whether input is period_id or run_id
        runs = DatabaseManager.execute_query("SELECT * FROM payroll_runs WHERE period_id = ? ORDER BY id DESC LIMIT 1", (run_id_or_period_id,))
        if runs:
            run = runs[0]
            run_id = run["id"]
        else:
            run_rows = DatabaseManager.execute_query("SELECT * FROM payroll_runs WHERE id = ?", (run_id_or_period_id,))
            if not run_rows:
                return
            run = run_rows[0]
            run_id = run["id"]
        period_id = run["period_id"]

        # 1. Lock period and run
        DatabaseManager.execute_non_query(
            "UPDATE payroll_runs SET status = 'Finalized', is_locked = 1, finalized_at = CURRENT_TIMESTAMP WHERE id = ?",
            (run_id,)
        )
        DatabaseManager.execute_non_query(
            "UPDATE payroll_periods SET status = 'Finalized', is_locked = 1, locked_at = CURRENT_TIMESTAMP, locked_by = ? WHERE id = ?",
            (user_name, period_id)
        )

        # 2. Process loan repayments for deducted loans
        details = DatabaseManager.execute_query("SELECT * FROM payroll_details WHERE run_id = ?", (run_id,))
        for d in details:
            emp_id = d["employee_id"]
            if d["loan_deduction"] > 0:
                _, loan_ids = LoanService.get_scheduled_deduction_for_payroll(emp_id, "Loan")
                if loan_ids:
                    LoanService.process_loan_repayment(loan_ids[0], run_id, to_decimal(d["loan_deduction"]), date.today())
            if d["advance_deduction"] > 0:
                _, adv_ids = LoanService.get_scheduled_deduction_for_payroll(emp_id, "Salary Advance")
                if adv_ids:
                    LoanService.process_loan_repayment(adv_ids[0], run_id, to_decimal(d["advance_deduction"]), date.today())

            # 3. Create bank payment record
            emp = DatabaseManager.execute_query("SELECT * FROM employees WHERE id = ?", (emp_id,))[0]
            DatabaseManager.execute_insert(
                """
                INSERT INTO bank_payments (run_id, employee_id, bank_name, bank_branch, account_number, account_holder, net_salary, payment_status)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'Unpaid')
                """,
                (run_id, emp_id, emp.get("bank_name", ""), emp.get("bank_branch", ""), emp.get("bank_account_number", ""), emp.get("account_holder", emp["full_name"]), d["net_salary"])
            )

        AuditService.log("FINALIZE_PAYROLL", "payroll_runs", run_id, "Approved", "Finalized", "Payroll locked and snapshot created")

    @staticmethod
    def reopen_payroll(run_id: int, user_name: str, reason: str):
        """Reopen a finalized payroll run. Requires reason for strict audit logging."""
        run = DatabaseManager.execute_query("SELECT * FROM payroll_runs WHERE id = ?", (run_id,))[0]
        period_id = run["period_id"]

        DatabaseManager.execute_non_query(
            "UPDATE payroll_runs SET status = 'Reopened', is_locked = 0, reopen_reason = ? WHERE id = ?",
            (reason, run_id)
        )
        DatabaseManager.execute_non_query(
            "UPDATE payroll_periods SET status = 'Reopened', is_locked = 0 WHERE id = ?",
            (period_id,)
        )
        AuditService.log("REOPEN_PAYROLL", "payroll_runs", run_id, "Finalized", "Reopened", f"Reopened by {user_name}. Reason: {reason}")
