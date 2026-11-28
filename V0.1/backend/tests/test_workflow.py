import pytest
import os
import tempfile
import sqlite3
from backend.services.employee_service import EmployeeService
from backend.services.attendance_service import AttendanceService
from backend.services.period_service import PeriodService
from backend.services.deduction_service import DeductionService
from backend.services.bonus_service import BonusService
from backend.services.payroll_service import PayrollService
from backend.services.backup_service import BackupService
from backend.services.excel_service import ExcelService
from backend.database.schema import init_database
from backend.database.connection import get_connection

@pytest.fixture(autouse=True)
def setup_workflow_env(monkeypatch):
    with tempfile.TemporaryDirectory() as temp_dir:
        test_db = os.path.join(temp_dir, "workflow_payroll.db")
        monkeypatch.setenv("PAYROLL_DB_PATH", test_db)
        init_database(test_db)
        yield test_db

class TestCompleteWorkflow:
    def test_full_payroll_lifecycle(self, tmp_path):
        # 1. Add employee
        emp_id = EmployeeService.add_employee({
            "employee_number": "EMP-999",
            "full_name": "Nimal Shantha",
            "basic_salary": 75000.0,
            "designation": "Production Executive"
        })
        assert emp_id > 0

        # 2. Edit employee
        updated = EmployeeService.update_employee(emp_id, {
            "employee_number": "EMP-999",
            "full_name": "Nimal Shantha Jayawardena",
            "basic_salary": 80000.0,
            "designation": "Senior Production Executive",
            "employment_status": "Active"
        })
        assert updated is True
        emp = EmployeeService.get_employee(emp_id)
        assert emp["basic_salary"] == 80000.0
        assert "Jayawardena" in emp["full_name"]

        # 3. Create Payroll Period
        p_id = PeriodService.create_period({
            "period_name": "November 2026",
            "start_date": "2026-11-01",
            "end_date": "2026-11-30",
            "working_days_divisor": 26
        })
        assert p_id > 0

        # 4. Enter Daily Attendance
        saved_cnt = AttendanceService.save_daily_sheet("2026-11-05", [{
            "employee_id": emp_id,
            "in_time": "08:15",
            "out_time": "18:00"
        }])
        assert saved_cnt == 1

        # 5. Edit Daily Attendance
        saved_cnt2 = AttendanceService.save_daily_sheet("2026-11-05", [{
            "employee_id": emp_id,
            "in_time": "08:00", # Changed to on-time
            "out_time": "19:00"  # Changed to 2 hours OT
        }])
        assert saved_cnt2 == 1
        att_range = AttendanceService.get_attendance_range("2026-11-05", "2026-11-05", emp_id)
        assert att_range[0]["late_minutes"] == 0
        assert att_range[0]["ot_hours"] == 2.0

        # 6. Add Bonus & Deduction
        BonusService.add_bonus({
            "employee_id": emp_id,
            "period_id": p_id,
            "category": "Attendance Bonus",
            "amount": 2500.0
        })
        DeductionService.add_deduction({
            "employee_id": emp_id,
            "period_id": p_id,
            "category": "Advance Money",
            "amount": 5000.0
        })

        # 7. Calculate Payroll Preview
        preview = PayrollService.calculate_payroll_preview(p_id)
        assert len(preview["rows"]) >= 1
        row = next(r for r in preview["rows"] if r["employee_id"] == emp_id)
        assert row["basic_salary"] == 80000.0
        assert row["attendance_bonus"] == 2500.0
        assert row["advance_deduction"] == 5000.0
        assert row["ot_hours"] == 2.0
        assert row["net_salary"] > 0

        # 8. Approve Payroll
        app_res = PayrollService.approve_payroll(p_id, "Chief Accountant")
        assert app_res["success"] is True

        # Check that approved snapshot is saved
        approved = PayrollService.get_approved_payroll(p_id)
        assert approved is not None
        assert approved["period"]["status"] == "Approved"

        # 9. Export Excel
        excel_path = tmp_path / "approved_payroll.xlsx"
        saved = ExcelService.export_payroll_workbook(p_id, str(excel_path))
        assert os.path.exists(saved)

        # 10. Backup Database
        bak_res = BackupService.create_backup("Manual_Test", "Testing workflow backup")
        assert bak_res["success"] is True
        bak_file = bak_res["backup_path"]
        assert os.path.exists(bak_file)

        # 11. Restore Database
        rest_res = BackupService.restore_backup(bak_file)
        assert rest_res["success"] is True

        # 12. Deactivate Employee (without deleting historical records)
        deact = EmployeeService.deactivate_employee(emp_id)
        assert deact is True
        emp_deact = EmployeeService.get_employee(emp_id)
        assert emp_deact["employment_status"] == "Inactive"
        
        # Verify employee history is still intact
        history = EmployeeService.get_employee_history(emp_id)
        assert len(history["attendance"]) > 0
        assert len(history["payroll"]) > 0
