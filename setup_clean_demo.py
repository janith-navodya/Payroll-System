"""
Clean Database Dummy Data and Setup Realistic Demo Data.
Removes legacy test runs and seeds clean, professional Sri Lankan staff records,
current payroll period (November 2026), attendance punches, and calculates payroll.
"""

from datetime import date, datetime, timedelta
from decimal import Decimal
from payroll_app.database.connection import DatabaseManager
from payroll_app.database.seed_data import initialize_database
from payroll_app.services.payroll_service import PayrollService
from payroll_app.services.attendance_service import AttendanceService
from payroll_app.services.loan_service import LoanService


def reset_and_seed_demo():
    print("[1/5] Initializing tables...")
    initialize_database()

    print("[2/5] Cleaning old dummy test data...")
    # Delete old test runs, details, and repayments
    DatabaseManager.execute_update("DELETE FROM payroll_details")
    DatabaseManager.execute_update("DELETE FROM payroll_runs")
    DatabaseManager.execute_update("DELETE FROM payroll_periods")
    DatabaseManager.execute_update("DELETE FROM loan_repayments")
    DatabaseManager.execute_update("DELETE FROM employee_loans")
    DatabaseManager.execute_update("DELETE FROM employee_bonuses")
    DatabaseManager.execute_update("DELETE FROM employee_deductions")
    DatabaseManager.execute_update("DELETE FROM attendance")
    DatabaseManager.execute_update("DELETE FROM employees")

    print("[3/5] Inserting clean institute employees (20-25 employee scale)...")
    clean_employees = [
        ("EMP-001", "Janith Navodya Rathnayake", "199412304589", "0771234567", 65000.00, "EPF-1001", "2021-03-01", "Senior Systems Engineer", "Active", "No. 12, Kandy Road, Kiribathgoda", "Commercial Bank of Ceylon", "Kiribathgoda", "8002345678"),
        ("EMP-002", "Kasun Chamara Perera", "198823405678", "0712345678", 125000.00, "EPF-1002", "2019-01-15", "Senior Accountant", "Active", "No. 78, High Level Road, Nugegoda", "Sampath Bank PLC", "Nugegoda", "101234567890"),
        ("EMP-003", "Sachini Nimasha Wickramasinghe", "199678901234", "0751234567", 78000.00, "EPF-1003", "2022-06-01", "Human Resources Officer", "Active", "No. 34, Station Road, Moratuwa", "Bank of Ceylon", "Moratuwa", "70012345678"),
        ("EMP-004", "Ruwan Tharaka Senanayake", "199012345678", "0781234567", 52000.00, "EPF-1004", "2023-02-15", "Operations Supervisor", "Active", "No. 56, Negombo Road, Wattala", "Hatton National Bank", "Wattala", "0456123456"),
        ("EMP-005", "Dilani Priyadarshani Fernando", "199556701234", "0723456789", 48000.00, "EPF-1005", "2023-08-01", "Administrative Assistant", "Active", "No. 19, Temple Road, Maharagama", "Peoples Bank", "Maharagama", "08920015678901"),
        ("EMP-006", "Chaminda Susantha Jayalath", "198734509876", "0764567890", 58000.00, "EPF-1006", "2020-11-01", "Technical Support Officer", "Active", "No. 88, Galle Road, Dehiwala", "Commercial Bank of Ceylon", "Dehiwala", "8009876543")
    ]

    sql_emp = """
        INSERT INTO employees (
            employee_number, full_name, nic_number, contact_number,
            basic_salary, epf_member_number, date_joined, designation_id,
            employment_status, address, bank_name, bank_branch, bank_account_number
        ) VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?, ?, ?, ?, ?)
    """
    emp_ids = []
    for emp in clean_employees:
        # emp has: emp_no, name, nic, contact, basic, epf, joined, desig_title, status, address, bank, branch, acc
        # Pass: emp_no, name, nic, contact, basic, epf, joined, status, address, bank, branch, acc
        data = (emp[0], emp[1], emp[2], emp[3], emp[4], emp[5], emp[6], emp[8], emp[9], emp[10], emp[11], emp[12])
        eid = DatabaseManager.execute_insert(sql_emp, data)
        emp_ids.append(eid)

    print("[4/5] Setting up current period: November 2026...")
    p_start = date(2026, 11, 1)
    p_end = date(2026, 11, 30)

    period_id = PayrollService.create_payroll_period(
        name="November 2026 Payroll",
        start_date=p_start,
        end_date=p_end,
        working_days_divisor=25,
        standard_hours=8.0,
        ot_multiplier=1.5,
        late_multiplier=1.0,
        grace_period_minutes=5
    )

    # Seed sample attendance for November
    print("[5/5] Logging realistic attendance punches and bonuses/advances...")
    # Add a salary advance for EMP-004
    LoanService.issue_loan(
        employee_id=emp_ids[3],
        loan_type="Salary Advance",
        loan_reference="ADV-202611-01",
        loan_date=date(2026, 11, 15),
        amount=Decimal("5000.00"),
        monthly_instalment=Decimal("5000.00"),
        number_of_instalments=1
    )

    # Add performance bonus for EMP-001
    DatabaseManager.execute_insert(
        """INSERT INTO employee_bonuses (
            employee_id, category_name, amount, bonus_date, is_epf_applicable, is_etf_applicable, is_taxable, description
        ) VALUES (?, 'Performance Bonus', 8000.00, '2026-11-20', 0, 0, 1, 'Q4 Project Completion Bonus')""",
        (emp_ids[0],)
    )

    # Attendance punches for active dates
    cur_date = p_start
    while cur_date <= date(2026, 11, 28):
        weekday = cur_date.weekday()
        if weekday < 5:  # Monday to Friday
            att_records = []
            for idx, eid in enumerate(emp_ids):
                # Standard punches with small variations
                if idx == 0 and cur_date.day == 10:
                    act_in = "08:45"  # 15 mins late
                    late_m = 15
                    status = "Late"
                else:
                    act_in = "08:30"
                    late_m = 0
                    status = "Present"

                if idx == 3 and cur_date.day in (12, 18):
                    act_out = "19:00"  # 2 hours OT
                    ot_m = 120
                else:
                    act_out = "17:00"
                    ot_m = 0

                att_records.append({
                    "employee_id": eid,
                    "attendance_date": cur_date,
                    "scheduled_in": "08:30",
                    "actual_in": act_in,
                    "scheduled_out": "17:00",
                    "actual_out": act_out,
                    "late_minutes": late_m,
                    "ot_minutes": ot_m,
                    "status": status,
                    "remarks": "Standard punch"
                })
            AttendanceService.bulk_record_attendance(att_records)
        cur_date += timedelta(days=1)

    print("Executing complete payroll calculation for November 2026...")
    run_id = PayrollService.calculate_payroll_run(period_id)
    print(f"[DONE] Successfully generated clean demo environment with payroll run ID: {run_id}!")


if __name__ == "__main__":
    reset_and_seed_demo()
