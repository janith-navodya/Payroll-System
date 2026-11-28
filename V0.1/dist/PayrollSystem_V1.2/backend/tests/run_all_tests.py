import unittest
import os
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from backend.engines.salary_engine import SalaryEngine, round_currency
from backend.engines.attendance_engine import AttendanceEngine
from backend.engines.statutory_engine import StatutoryEngine
from backend.services.excel_service import ExcelService
from backend.services.payroll_service import PayrollService
from backend.services.employee_service import EmployeeService
from backend.services.attendance_service import AttendanceService
from backend.services.period_service import PeriodService
from backend.services.deduction_service import DeductionService
from backend.services.bonus_service import BonusService
from backend.services.backup_service import BackupService
from backend.database.schema import init_database

class TestPayrollSystem(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.test_db = os.path.join(self.temp_dir.name, "test_payroll.db")
        os.environ["PAYROLL_DB_PATH"] = self.test_db
        init_database(self.test_db)

    def tearDown(self):
        self.temp_dir.cleanup()

    # 1. Salary per day calculation
    def test_01_salary_per_day(self):
        engine = SalaryEngine(working_days_divisor=25, standard_shift_hours=8)
        rates = engine.calculate_rates(50000)
        self.assertEqual(rates["daily_rate"], Decimal("2000.00"))
        self.assertEqual(rates["display_daily"], Decimal("2000.00"))

        engine26 = SalaryEngine(working_days_divisor=26, standard_shift_hours=8)
        rates26 = engine26.calculate_rates(50000)
        self.assertEqual(rates26["display_daily"], Decimal("1923.08"))

    # 2. Salary per hour calculation
    def test_02_salary_per_hour(self):
        engine = SalaryEngine(working_days_divisor=25, standard_shift_hours=8)
        rates = engine.calculate_rates(50000)
        self.assertEqual(rates["hourly_rate"], Decimal("250.00"))
        self.assertEqual(rates["display_hourly"], Decimal("250.00"))

    # 3. Salary per minute calculation
    def test_03_salary_per_minute(self):
        engine = SalaryEngine(working_days_divisor=25, standard_shift_hours=8)
        rates = engine.calculate_rates(50000)
        self.assertAlmostEqual(float(rates["minute_rate"]), 250.0 / 60.0, places=5)
        self.assertEqual(rates["display_minute"], Decimal("4.1667"))

    # 4. Late deduction calculation
    def test_04_late_deduction(self):
        engine = SalaryEngine(working_days_divisor=25, standard_shift_hours=8)
        late_ded = engine.calculate_late_deduction(50000, total_late_minutes=45)
        self.assertEqual(late_ded, Decimal("187.50"))
        self.assertEqual(engine.calculate_late_deduction(50000, 0), Decimal("0.00"))

    # 5. Overtime calculation
    def test_05_overtime_calculation(self):
        engine = SalaryEngine(working_days_divisor=25, standard_shift_hours=8, ot_multiplier=1.5)
        ot = engine.calculate_overtime(50000, total_ot_hours=10)
        self.assertEqual(ot["ot_rate"], Decimal("375.00"))
        self.assertEqual(ot["ot_payment"], Decimal("3750.00"))

    # 6. Advance deductions
    def test_06_advance_deductions(self):
        emp_id = EmployeeService.add_employee({
            "employee_number": "TEST-001",
            "full_name": "Test Advance Employee",
            "basic_salary": 60000.0
        })
        p_id = PeriodService.create_period({
            "period_name": "Test Period Advance",
            "start_date": "2026-05-01",
            "end_date": "2026-05-31",
            "working_days_divisor": 25
        })
        DeductionService.add_deduction({
            "employee_id": emp_id,
            "period_id": p_id,
            "category": "Advance Money",
            "amount": 5000.0
        })
        d_map = DeductionService.get_period_deductions_map(p_id)
        self.assertEqual(d_map[emp_id]["advance"], 5000.0)

    # 7. Loan installment calculations
    def test_07_loan_installment_calculations(self):
        emp_id = EmployeeService.add_employee({
            "employee_number": "TEST-002",
            "full_name": "Test Loan Employee",
            "basic_salary": 80000.0
        })
        p_id = PeriodService.create_period({
            "period_name": "Test Period Loan",
            "start_date": "2026-05-01",
            "end_date": "2026-05-31",
            "working_days_divisor": 25
        })
        DeductionService.add_deduction({
            "employee_id": emp_id,
            "period_id": p_id,
            "category": "Loan Installments",
            "amount": 10000.0,
            "total_loan_amount": 50000.0
        })
        ded_row = DeductionService.list_deductions(period_id=p_id, employee_id=emp_id)[0]
        self.assertEqual(ded_row["remaining_balance"], 40000.0)

        # Approve to reduce balance
        PayrollService.approve_payroll(p_id, "Test Manager")
        updated_ded = DeductionService.list_deductions(period_id=p_id, employee_id=emp_id)[0]
        self.assertEqual(updated_ded["remaining_balance"], 30000.0)

    # 8. Bonus calculations
    def test_08_bonus_calculations(self):
        emp_id = EmployeeService.add_employee({"employee_number": "TEST-003", "full_name": "Bonus Emp", "basic_salary": 70000})
        p_id = PeriodService.create_period({"period_name": "P-Bonus", "start_date": "2026-06-01", "end_date": "2026-06-30"})
        BonusService.add_bonus({"employee_id": emp_id, "period_id": p_id, "category": "Attendance Bonus", "amount": 3000})
        BonusService.add_bonus({"employee_id": emp_id, "period_id": p_id, "category": "Yearly Bonus", "amount": 15000})
        b_map = BonusService.get_period_bonuses_map(p_id)
        self.assertEqual(b_map[emp_id]["attendance_bonus"], 3000.0)
        self.assertEqual(b_map[emp_id]["other_bonuses"], 15000.0)

    # 9. Allowance calculations
    def test_09_allowance_calculations(self):
        emp_id = EmployeeService.add_employee({"employee_number": "TEST-004", "full_name": "Allow Emp", "basic_salary": 45000})
        p_id = PeriodService.create_period({"period_name": "P-Allow", "start_date": "2026-06-01", "end_date": "2026-06-30"})
        BonusService.add_bonus({"employee_id": emp_id, "period_id": p_id, "category": "Allowances", "amount": 7500})
        b_map = BonusService.get_period_bonuses_map(p_id)
        self.assertEqual(b_map[emp_id]["allowances"], 7500.0)

    # 10. EPF calculations
    def test_10_epf_calculations(self):
        stat = StatutoryEngine(employee_epf_rate=Decimal("0.08"), employer_epf_rate=Decimal("0.12"))
        res = stat.calculate_contributions(100000)
        self.assertEqual(res["employee_epf"], Decimal("8000.00"))
        self.assertEqual(res["employer_epf"], Decimal("12000.00"))

    # 11. ETF calculations
    def test_11_etf_calculations(self):
        stat = StatutoryEngine(employer_etf_rate=Decimal("0.03"))
        res = stat.calculate_contributions(100000)
        self.assertEqual(res["employer_etf"], Decimal("3000.00"))
        # Employer ETF is NOT deducted from employee
        self.assertEqual(res["employee_side_deduction"], Decimal("8000.00"))

    # 12. Net salary calculation
    def test_12_net_salary_calculation(self):
        emp_id = EmployeeService.add_employee({"employee_number": "TEST-005", "full_name": "Net Emp", "basic_salary": 100000})
        p_id = PeriodService.create_period({"period_name": "P-Net", "start_date": "2026-07-01", "end_date": "2026-07-31", "working_days_divisor": 25})
        AttendanceService.save_daily_sheet("2026-07-05", [{
            "employee_id": emp_id,
            "in_time": "08:45",
            "out_time": "19:00"
        }])
        BonusService.add_bonus({"employee_id": emp_id, "period_id": p_id, "category": "Allowances", "amount": 5000})
        DeductionService.add_deduction({"employee_id": emp_id, "period_id": p_id, "category": "Advance Money", "amount": 5000})

        preview = PayrollService.calculate_payroll_preview(p_id)
        row = next(r for r in preview["rows"] if r["employee_id"] == emp_id)
        self.assertEqual(row["basic_salary"], 100000.0)
        self.assertEqual(row["allowances"], 5000.0)
        self.assertEqual(row["employee_epf"], 8000.0)
        self.assertEqual(row["net_salary"], round(row["gross_earnings"] - row["total_deductions"], 2))
        self.assertGreater(row["net_salary"], 0)

    # 13. Payroll period date filtering
    def test_13_payroll_period_date_filtering(self):
        emp_id = EmployeeService.add_employee({"employee_number": "TEST-006", "full_name": "Filter Emp", "basic_salary": 50000})
        p1_id = PeriodService.create_period({"period_name": "P1", "start_date": "2026-05-01", "end_date": "2026-05-15"})
        p2_id = PeriodService.create_period({"period_name": "P2", "start_date": "2026-05-16", "end_date": "2026-05-31"})

        AttendanceService.save_daily_sheet("2026-05-05", [{"employee_id": emp_id, "in_time": "08:30", "out_time": "17:00"}])
        AttendanceService.save_daily_sheet("2026-05-20", [{"employee_id": emp_id, "in_time": "09:00", "out_time": "17:00"}])

        t1 = AttendanceService.get_period_totals("2026-05-01", "2026-05-15")
        t2 = AttendanceService.get_period_totals("2026-05-16", "2026-05-31")
        self.assertEqual(t1[emp_id]["total_late_minutes"], 30)
        self.assertEqual(t2[emp_id]["total_late_minutes"], 60)

    # 14. Excel export totals
    def test_14_excel_export_totals(self):
        import openpyxl
        emp_id = EmployeeService.add_employee({"employee_number": "TEST-007", "full_name": "Excel Emp", "basic_salary": 80000})
        p_id = PeriodService.create_period({"period_name": "Excel Test Period", "start_date": "2026-08-01", "end_date": "2026-08-31"})
        
        target_file = os.path.join(self.temp_dir.name, "test_payroll_export.xlsx")
        saved_path = ExcelService.export_payroll_workbook(p_id, target_file)
        self.assertTrue(os.path.exists(saved_path))
        self.assertGreater(os.path.getsize(saved_path), 1000)

        wb = openpyxl.load_workbook(saved_path)
        self.assertIn("Payroll Sheet", wb.sheetnames)
        self.assertIn("Attendance Breakdown", wb.sheetnames)
        ws = wb["Payroll Sheet"]
        self.assertIn("PAYROLL STATEMENT", str(ws["A1"].value))

    # Complete application workflow test
    def test_15_complete_application_workflow(self):
        # Add employee
        emp_id = EmployeeService.add_employee({
            "employee_number": "EMP-888",
            "full_name": "Kamal Priyantha",
            "basic_salary": 72000.0,
            "designation": "Technician"
        })
        self.assertGreater(emp_id, 0)

        # Edit employee
        updated = EmployeeService.update_employee(emp_id, {
            "employee_number": "EMP-888",
            "full_name": "Kamal Priyantha Silva",
            "basic_salary": 75000.0,
            "designation": "Senior Technician",
            "employment_status": "Active"
        })
        self.assertTrue(updated)

        # Create period
        p_id = PeriodService.create_period({
            "period_name": "Workflow Period",
            "start_date": "2026-09-01",
            "end_date": "2026-09-30",
            "working_days_divisor": 25
        })

        # Enter daily attendance
        AttendanceService.save_daily_sheet("2026-09-05", [{"employee_id": emp_id, "in_time": "08:10", "out_time": "18:00"}])

        # Edit daily attendance
        AttendanceService.save_daily_sheet("2026-09-05", [{"employee_id": emp_id, "in_time": "08:00", "out_time": "19:00"}])

        # Calculate payroll
        preview = PayrollService.calculate_payroll_preview(p_id)
        self.assertGreaterEqual(len(preview["rows"]), 1)

        # Approve payroll
        app_res = PayrollService.approve_payroll(p_id, "Finance Director")
        self.assertTrue(app_res["success"])

        # Backup database
        bak_res = BackupService.create_backup("Workflow_Test")
        self.assertTrue(bak_res["success"])

        # Restore database
        rest_res = BackupService.restore_backup(bak_res["backup_path"])
        self.assertTrue(rest_res["success"])

        # Deactivate employee
        deact = EmployeeService.deactivate_employee(emp_id)
        self.assertTrue(deact)
        emp_deact = EmployeeService.get_employee(emp_id)
        self.assertEqual(emp_deact["employment_status"], "Inactive")

        # History preserved
        hist = EmployeeService.get_employee_history(emp_id)
        self.assertGreater(len(hist["attendance"]), 0)
        self.assertGreater(len(hist["payroll"]), 0)

if __name__ == "__main__":
    unittest.main(verbosity=2)
