"""
Loans and Salary Advances Service.
Manages employee loans, salary advances, automated instalment deductions,
repayment histories, and balance settlements.
"""

from decimal import Decimal
from typing import List, Dict, Any, Optional
from datetime import date
from ..database.connection import DatabaseManager
from ..engines.salary_engine import to_decimal, round_currency
from ..core.audit import AuditService


class LoanService:
    @staticmethod
    def get_employee_loans(employee_id: Optional[int] = None, status: Optional[str] = "Active") -> List[Dict[str, Any]]:
        """Retrieve loans filtered by employee and/or status."""
        sql = """
            SELECT l.*, e.employee_number, e.full_name, e.nic_number
            FROM employee_loans l
            JOIN employees e ON l.employee_id = e.id
            WHERE 1=1
        """
        params = []
        if employee_id:
            sql += " AND l.employee_id = ?"
            params.append(employee_id)
        if status and status != "All":
            sql += " AND l.status = ?"
            params.append(status)

        sql += " ORDER BY l.loan_date DESC"
        return DatabaseManager.execute_query(sql, tuple(params))

    @staticmethod
    def issue_loan(
        employee_id: int,
        loan_type: str,
        loan_reference: str,
        loan_date: date,
        amount: Decimal,
        monthly_instalment: Decimal,
        number_of_instalments: int,
        start_period_id: Optional[int] = None,
        interest_rate: Decimal = Decimal("0.0")
    ) -> int:
        """Issue a new loan or salary advance."""
        amt = float(to_decimal(amount))
        inst = float(to_decimal(monthly_instalment))
        sql = """
            INSERT INTO employee_loans (
                employee_id, loan_type, loan_reference, loan_date, original_amount,
                monthly_instalment, number_of_instalments, outstanding_balance,
                start_period_id, interest_rate, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Active')
        """
        loan_id = DatabaseManager.execute_insert(
            sql,
            (employee_id, loan_type, loan_reference, str(loan_date), amt, inst, number_of_instalments, amt, start_period_id, float(interest_rate))
        )
        AuditService.log("ISSUE_LOAN", "employee_loans", loan_id, None, {"type": loan_type, "amount": amt, "ref": loan_reference})
        return loan_id

    @staticmethod
    def get_scheduled_deduction_for_payroll(employee_id: int, loan_type: str = "Loan") -> tuple[Decimal, List[int]]:
        """
        Calculate total instalment amount to deduct in the current payroll run.
        Never deducts more than the remaining outstanding balance.
        Returns: (total_deduction_amount, list_of_loan_ids)
        """
        loans = DatabaseManager.execute_query(
            "SELECT * FROM employee_loans WHERE employee_id = ? AND loan_type = ? AND status = 'Active'",
            (employee_id, loan_type)
        )
        total_deduct = Decimal("0.00")
        active_ids = []
        for l in loans:
            bal = to_decimal(l["outstanding_balance"])
            inst = to_decimal(l["monthly_instalment"])
            if bal > 0:
                deduct = min(inst, bal)
                total_deduct += deduct
                active_ids.append(l["id"])

        return round_currency(total_deduct), active_ids

    @staticmethod
    def process_loan_repayment(loan_id: int, payroll_run_id: int, amount: Decimal, repayment_date: date):
        """Record repayment, deduct from outstanding balance, and mark Completed if settled."""
        rows = DatabaseManager.execute_query("SELECT * FROM employee_loans WHERE id = ?", (loan_id,))
        if not rows:
            return
        loan = rows[0]
        cur_bal = to_decimal(loan["outstanding_balance"])
        repay = min(to_decimal(amount), cur_bal)
        new_bal = round_currency(cur_bal - repay)

        new_status = "Completed" if new_bal <= Decimal("0.01") else "Active"

        # Record repayment history
        ins_sql = """
            INSERT INTO loan_repayments (loan_id, period_id, repayment_date, amount_paid, balance_after)
            VALUES (?, ?, ?, ?, ?)
        """
        DatabaseManager.execute_insert(ins_sql, (loan_id, payroll_run_id, str(repayment_date), float(repay), float(new_bal)))

        # Update loan balance
        upd_sql = "UPDATE employee_loans SET outstanding_balance = ?, status = ? WHERE id = ?"
        DatabaseManager.execute_non_query(upd_sql, (float(new_bal), new_status, loan_id))
