"""
Bank Payment Management Service.
Handles salary payment schedules, bank file generation (SLIPS / CEFT format),
payment reconciliation, and status tracking.
"""

import csv
import io
from typing import List, Dict, Any, Optional
from datetime import date
from ..database.connection import DatabaseManager
from ..core.audit import AuditService


class BankPaymentService:
    @staticmethod
    def get_payment_schedule(run_id: int) -> List[Dict[str, Any]]:
        """Fetch bank payment schedule for a specific payroll run."""
        sql = """
            SELECT bp.*, e.employee_number, e.full_name, e.nic_number
            FROM bank_payments bp
            JOIN employees e ON bp.employee_id = e.id
            WHERE bp.run_id = ?
            ORDER BY e.employee_number ASC
        """
        return DatabaseManager.execute_query(sql, (run_id,))

    @staticmethod
    def generate_bank_csv(run_id: int) -> str:
        """
        Generate Sri Lankan standard Bank SLIPS / CEFT bulk payment CSV text.
        Columns: Beneficiary Name, Account Number, Bank Name, Branch, Amount, Reference, NIC
        """
        payments = BankPaymentService.get_payment_schedule(run_id)
        output = io.StringIO()
        writer = csv.writer(output)

        # Header row
        writer.writerow(["Beneficiary Name", "Account Number", "Bank Name", "Branch", "Amount (LKR)", "Reference", "NIC"])

        for p in payments:
            writer.writerow([
                p.get("account_holder") or p.get("full_name"),
                p.get("account_number", ""),
                p.get("bank_name", ""),
                p.get("bank_branch", ""),
                f"{float(p.get('net_salary', 0.0)):.2f}",
                f"SAL-{run_id}-{p.get('employee_number')}",
                p.get("nic_number", "")
            ])

        return output.getvalue()

    @staticmethod
    def mark_payment_status(payment_id: int, status: str, reference: str = ""):
        """Mark payment as Paid or Failed with bank reference number."""
        sql = """
            UPDATE bank_payments
            SET payment_status = ?, payment_reference = ?, payment_date = CURRENT_TIMESTAMP
            WHERE id = ?
        """
        DatabaseManager.execute_non_query(sql, (status, reference, payment_id))
        AuditService.log("UPDATE_PAYMENT", "bank_payments", payment_id, None, status, f"Ref: {reference}")
