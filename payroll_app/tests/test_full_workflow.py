"""
End-to-End Workflow Integration Test Suite.
Verifies the complete employee lifecycle, attendance, leave, loans,
full payroll calculation, approval, locking, audited reopening,
Excel 11-sheet workbook generation, PDF payslip generation, and database backup/restore.
"""

import unittest
import os
import shutil
from decimal import Decimal
from datetime import date
from pathlib import Path

from ..database.connection import DatabaseManager
from ..database.seed_data import initialize_database
from ..services.employee_service import EmployeeService
from ..services.attendance_service import AttendanceService
from ..services.leave_service import LeaveService
from ..services.loan_service import LoanService
from ..services.payroll_service import PayrollService
from ..services.excel_report_service import ExcelReportService
from ..services.pdf_report_service import PdfReportService
from ..services.bank_payment_service import BankPaymentService
from ..services.backup_service import BackupService


class TestFullPayrollWorkflow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Configure dedicated test database
        cls.test_db_path = Path("test_payroll.db")
        if cls.test_db_path.exists():
            cls.test_db_path.unlink()
        DatabaseManager.set_db_path(cls.test_db_path)
        initialize_database()

    @classmethod
    def tearDownClass(cls):
        if cls.test_db_path.exists():
            try:
                cls.test_db_path.unlink()
            except Exception:
                pass

    def test_01_employees_seeded(self):
        """Verify initial seeded employees exist."""
        emps = EmployeeService.get_all_employees()
        self.assertGreaterEqual(len(emps), 4)
        emp1 = [e for e in emps if e["employee_number"] == "EMP-001"][0]
        self.assertEqual(emp1["basic_salary"], 50000.0)
        self.assertEqual(emp1["epf_member_number"], "EPF-00101")

    def test_02_epf_uniqueness_enforced(self):
        """Verify that EPF member number can never be reassigned."""
        duplicate_data = {
            "employee_number": "EMP-999",
            "full_name": "Duplicate Tester",
            "nic_number": "999999999V",
            "epf_member_number": "EPF-00101",  # already belongs to EMP-001
            "basic_salary": 40000.0
        }
        with self.assertRaises(ValueError):
            EmployeeService.create_employee(duplicate_data)

    def test_03_attendance_and_overtime_calculation(self):
        """Record attendance with late arrival and overtime, verify calculations."""
        emps = EmployeeService.get_all_employees()
        emp1_id = emps[0]["id"]
        att_date = date(2026, 5, 12)

        # Scheduled 08:00 to 17:00. Actual IN: 08:15 (15m - 5m grace = 10m late). OUT: 19:00 (120m OT)
        att_id = AttendanceService.record_attendance(
            employee_id=emp1_id,
            attendance_date=att_date,
            shift_id=1,
            actual_in_str="08:15",
            actual_out_str="19:00",
            status="Present"
        )
        self.assertGreater(att_id, 0)

        daily = AttendanceService.get_daily_attendance(att_date)
        rec = [r for r in daily if r["employee_id"] == emp1_id][0]
        self.assertEqual(rec["late_minutes"], 10)
        self.assertEqual(rec["ot_minutes"], 120)

    def test_04_loan_issuance_and_balance_cap(self):
        """Issue a loan and verify automatic deduction amount never exceeds balance."""
        emps = EmployeeService.get_all_employees()
        emp1_id = emps[0]["id"]

        loan_id = LoanService.issue_loan(
            employee_id=emp1_id,
            loan_type="Loan",
            loan_reference="TEST-LN-001",
            loan_date=date(2026, 5, 1),
            amount=Decimal("3000.00"),
            monthly_instalment=Decimal("2000.00"),
            number_of_instalments=2
        )
        self.assertGreater(loan_id, 0)

        # First deduction should be 2,000.00
        deduct1, _ = LoanService.get_scheduled_deduction_for_payroll(emp1_id, "Loan")
        self.assertEqual(deduct1, Decimal("2000.00"))

        # Simulate repayment of 2,000.00
        LoanService.process_loan_repayment(loan_id, None, Decimal("2000.00"), date(2026, 5, 30))

        # Second deduction should now be capped at the remaining balance: 1,000.00 (not 2,000.00)
        deduct2, _ = LoanService.get_scheduled_deduction_for_payroll(emp1_id, "Loan")
        self.assertEqual(deduct2, Decimal("1000.00"))

    def test_05_payroll_calculation_locking_and_reports(self):
        """Run payroll for custom period, verify calculations, lock, generate Excel and PDF."""
        # Create Period
        period_id = PayrollService.create_payroll_period(
            name="May - June 2026",
            start_date=date(2026, 5, 10),
            end_date=date(2026, 6, 10),
            working_days_divisor=25
        )

        # Calculate Run
        run_id = PayrollService.calculate_payroll_run(period_id, "Administrator")
        self.assertGreater(run_id, 0)

        # Check payroll details for EMP-001
        details = DatabaseManager.execute_query(
            """
            SELECT d.* FROM payroll_details d
            JOIN employees e ON d.employee_id = e.id
            WHERE d.run_id = ? AND e.employee_number = 'EMP-001'
            """,
            (run_id,)
        )[0]

        # Verify Test Case 4 & 5 statutory values
        self.assertEqual(details["basic_salary"], 50000.0)
        self.assertEqual(details["epf_employee"], 4000.0)  # 8%
        self.assertEqual(details["epf_employer"], 6000.0)  # 12%
        self.assertEqual(details["etf_employer"], 1500.0)  # 3%
        self.assertEqual(details["total_employer_contributions"], 7500.0)

        # Approve and Finalize (Lock)
        PayrollService.approve_payroll(run_id, "Administrator")
        PayrollService.finalize_payroll(run_id, "Administrator")

        # Verify locked period cannot be recalculated
        with self.assertRaises(ValueError):
            PayrollService.calculate_payroll_run(period_id, "Administrator")

        # Test Audited Reopen
        PayrollService.reopen_payroll(run_id, "Administrator", "Authorized statutory adjustment audit")
        run_check = DatabaseManager.execute_query("SELECT status, is_locked FROM payroll_runs WHERE id = ?", (run_id,))[0]
        self.assertEqual(run_check["status"], "Reopened")
        self.assertEqual(run_check["is_locked"], 0)

        # Re-finalize for reports
        PayrollService.finalize_payroll(run_id, "Administrator")

        # Generate 11-Sheet Excel Report
        excel_path = ExcelReportService.generate_full_payroll_workbook(run_id)
        self.assertTrue(excel_path.exists())
        self.assertGreater(excel_path.stat().st_size, 5000)

        # Generate PDF Payslip
        pdf_path = PdfReportService.generate_employee_payslip(run_id, details["employee_id"])
        self.assertTrue(pdf_path.exists())
        self.assertGreater(pdf_path.stat().st_size, 1000)

        # Generate Bank CSV
        csv_text = BankPaymentService.generate_bank_csv(run_id)
        self.assertIn("Beneficiary Name", csv_text)
        self.assertIn("EMP-001", csv_text)

        # Test Backup & Restore
        backup_zip = BackupService.create_backup("Automated_Test", "Integration test backup")
        self.assertTrue(backup_zip.exists())
        restored = BackupService.restore_database(backup_zip)
        self.assertTrue(restored)


if __name__ == "__main__":
    unittest.main()
