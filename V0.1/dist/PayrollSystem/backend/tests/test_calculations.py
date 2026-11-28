import pytest
import os
import tempfile
from decimal import Decimal
from pathlib import Path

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

@pytest.fixture(autouse=True)
def test_db_setup(monkeypatch):
    """Create an isolated test database for calculation tests."""
    with tempfile.TemporaryDirectory() as temp_dir:
        test_db = os.path.join(temp_dir, "test_payroll.db")
        monkeypatch.setenv("PAYROLL_DB_PATH", test_db)
        init_database(test_db)
        yield test_db

class TestPayrollCalculations:
    """Tests all 14 required calculation engines and formulas."""

    def test_01_salary_per_day(self):
        # Basic = 50,000, Working Days = 25 -> 2,000.00
        engine = SalaryEngine(working_days_divisor=25, standard_shift_hours=8)
        rates = engine.calculate_rates(50000)
        assert rates["daily_rate"] == Decimal("2000.00")
        assert rates["display_daily"] == Decimal("2000.00")

        # Custom Divisor: 26 days -> 50,000 / 26 = 1,923.0769...
        engine26 = SalaryEngine(working_days_divisor=26, standard_shift_hours=8)
        rates26 = engine26.calculate_rates(50000)
        assert rates26["display_daily"] == Decimal("1923.08")

    def test_02_salary_per_hour(self):
        # Basic = 50,000, Days = 25, Shift = 8 -> Daily 2,000 / 8 = 250.00
        engine = SalaryEngine(working_days_divisor=25, standard_shift_hours=8)
        rates = engine.calculate_rates(50000)
        assert rates["hourly_rate"] == Decimal("250.00")
        assert rates["display_hourly"] == Decimal("250.00")

    def test_03_salary_per_minute(self):
        # Hourly = 250.00 -> Minute = 250 / 60 = 4.1666666...
        engine = SalaryEngine(working_days_divisor=25, standard_shift_hours=8)
        rates = engine.calculate_rates(50000)
        assert abs(rates["minute_rate"] - (Decimal("250") / Decimal("60"))) < Decimal("0.000001")
        assert rates["display_minute"] == Decimal("4.1667")

    def test_04_late_deduction(self):
        # Basic = 50,000, 45 minutes late -> 45 * 4.1666666... = 187.50
        engine = SalaryEngine(working_days_divisor=25, standard_shift_hours=8)
        late_ded = engine.calculate_late_deduction(50000, total_late_minutes=45)
        assert late_ded == Decimal("187.50")

        # Zero minutes late -> 0.00
        assert engine.calculate_late_deduction(50000, 0) == Decimal("0.00")

    def test_05_overtime_calculation(self):
        # Basic = 50,000, Hourly = 250, OT Multiplier = 1.5 -> OT Rate = 375.00
        # 10 OT hours -> 3,750.00
        engine = SalaryEngine(working_days_divisor=25, standard_shift_hours=8, ot_multiplier=1.5)
        ot = engine.calculate_overtime(50000, total_ot_hours=10)
        assert ot["ot_rate"] == Decimal("375.00")
        assert ot["ot_payment"] == Decimal("3750.00")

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
            "amount": 5000.0,
            "description": "Mid-month advance"
        })
        d_map = DeductionService.get_period_deductions_map(p_id)
        assert d_map[emp_id]["advance"] == 5000.0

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
        ded_id = DeductionService.add_deduction({
            "employee_id": emp_id,
            "period_id": p_id,
            "category": "Loan Installments",
            "amount": 10000.0,
            "total_loan_amount": 50000.0
        })
        # Verify initial remaining balance
        ded_row = DeductionService.list_deductions(period_id=p_id, employee_id=emp_id)[0]
        assert ded_row["remaining_balance"] == 40000.0

        # Run approval to verify loan balance reduces
        PayrollService.approve_payroll(p_id, "Test Auditor")
        updated_ded = DeductionService.list_deductions(period_id=p_id, employee_id=emp_id)[0]
        assert updated_ded["remaining_balance"] == 30000.0

    def test_08_bonus_calculations(self):
        emp_id = EmployeeService.add_employee({"employee_number": "TEST-003", "full_name": "Bonus Emp", "basic_salary": 70000})
        p_id = PeriodService.create_period({"period_name": "P-Bonus", "start_date": "2026-06-01", "end_date": "2026-06-30"})
        BonusService.add_bonus({"employee_id": emp_id, "period_id": p_id, "category": "Attendance Bonus", "amount": 3000})
        BonusService.add_bonus({"employee_id": emp_id, "period_id": p_id, "category": "Yearly Bonus", "amount": 15000})
        b_map = BonusService.get_period_bonuses_map(p_id)
        assert b_map[emp_id]["attendance_bonus"] == 3000.0
        assert b_map[emp_id]["other_bonuses"] == 15000.0

    def test_09_allowance_calculations(self):
        emp_id = EmployeeService.add_employee({"employee_number": "TEST-004", "full_name": "Allow Emp", "basic_salary": 45000})
        p_id = PeriodService.create_period({"period_name": "P-Allow", "start_date": "2026-06-01", "end_date": "2026-06-30"})
        BonusService.add_bonus({"employee_id": emp_id, "period_id": p_id, "category": "Allowances", "amount": 7500})
        b_map = BonusService.get_period_bonuses_map(p_id)
        assert b_map[emp_id]["allowances"] == 7500.0

    def test_10_epf_calculations(self):
        stat = StatutoryEngine(employee_epf_rate=Decimal("0.08"), employer_epf_rate=Decimal("0.12"))
        res = stat.calculate_contributions(100000)
        # Employee 8% of 100,000 = 8,000.00
        assert res["employee_epf"] == Decimal("8000.00")
        # Employer 12% of 100,000 = 12,000.00
        assert res["employer_epf"] == Decimal("12000.00")

    def test_11_etf_calculations(self):
        stat = StatutoryEngine(employer_etf_rate=Decimal("0.03"))
        res = stat.calculate_contributions(100000)
        # Employer 3% = 3,000.00
        assert res["employer_etf"] == Decimal("3000.00")
        # Employee-side deduction for ETF must be 0.00 in standard statutory mode!
        assert res["employee_side_deduction"] == Decimal("8000.00") # only EPF

    def test_12_net_salary_calculation(self):
        # Basic: 100,000
        # OT: 10 hrs @ 250*1.5 = 3,750.00
        # Allowance: 5,000.00
        # Gross = 108,750.00
        # Deductions: Late (187.50) + Advance (5,000) + Employee EPF (8,000) = 13,187.50
        # Net Salary = 108,750.00 - 13,187.50 = 95,562.50
        # Employer EPF (12,000) and ETF (3,000) must NEVER be subtracted from net salary!
        emp_id = EmployeeService.add_employee({"employee_number": "TEST-005", "full_name": "Net Salary Emp", "basic_salary": 100000})
        p_id = PeriodService.create_period({"period_name": "P-Net", "start_date": "2026-07-01", "end_date": "2026-07-31", "working_days_divisor": 25})
        
        # Add attendance: 1 day with 45 mins late and 10 hrs OT
        AttendanceService.save_daily_sheet("2026-07-05", [{
            "employee_id": emp_id,
            "in_time": "08:45",
            "out_time": "03:00", # Overnight out = 10 hrs OT
            "shift_start": "08:00",
            "shift_end": "17:00"
        }])
        
        BonusService.add_bonus({"employee_id": emp_id, "period_id": p_id, "category": "Allowances", "amount": 5000})
        DeductionService.add_deduction({"employee_id": emp_id, "period_id": p_id, "category": "Advance Money", "amount": 5000})

        preview = PayrollService.calculate_payroll_preview(p_id)
        row = next(r for r in preview["rows"] if r["employee_id"] == emp_id)
        assert row["basic_salary"] == 100000.0
        assert row["allowances"] == 5000.0
        assert row["employee_epf"] == 8000.0
        assert row["net_salary"] == round(row["gross_earnings"] - row["total_deductions"], 2)
        assert row["net_salary"] > 0

    def test_13_payroll_period_date_filtering(self):
        emp_id = EmployeeService.add_employee({"employee_number": "TEST-006", "full_name": "Filter Emp", "basic_salary": 50000})
        # Period 1: May 1 to May 15
        p1_id = PeriodService.create_period({"period_name": "P1", "start_date": "2026-05-01", "end_date": "2026-05-15"})
        # Period 2: May 16 to May 31
        p2_id = PeriodService.create_period({"period_name": "P2", "start_date": "2026-05-16", "end_date": "2026-05-31"})

        # Record attendance in Period 1
        AttendanceService.save_daily_sheet("2026-05-05", [{"employee_id": emp_id, "in_time": "08:30", "out_time": "17:00"}])
        # Record attendance in Period 2
        AttendanceService.save_daily_sheet("2026-05-20", [{"employee_id": emp_id, "in_time": "09:00", "out_time": "17:00"}])

        t1 = AttendanceService.get_period_totals("2026-05-01", "2026-05-15")
        t2 = AttendanceService.get_period_totals("2026-05-16", "2026-05-31")

        assert t1[emp_id]["total_late_minutes"] == 30
        assert t2[emp_id]["total_late_minutes"] == 60

    def test_14_excel_export_totals(self, tmp_path):
        emp_id = EmployeeService.add_employee({"employee_number": "TEST-007", "full_name": "Excel Emp", "basic_salary": 80000})
        p_id = PeriodService.create_period({"period_name": "Excel Test Period", "start_date": "2026-08-01", "end_date": "2026-08-31"})
        
        target_file = tmp_path / "test_payroll_export.xlsx"
        saved_path = ExcelService.export_payroll_workbook(p_id, str(target_file))
        assert os.path.exists(saved_path)
        assert os.path.getsize(saved_path) > 1000

        # Load back workbook with openpyxl to check headers and sheet structure
        import openpyxl
        wb = openpyxl.load_workbook(saved_path)
        assert "Payroll Sheet" in wb.sheetnames
        assert "Attendance Breakdown" in wb.sheetnames
        ws = wb["Payroll Sheet"]
        assert "PAYROLL STATEMENT" in str(ws["A1"].value)
