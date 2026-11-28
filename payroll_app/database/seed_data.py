"""
Database Initialization and Seeding.
Creates all database tables and populates essential default data:
- Default Company Profile
- Default User Accounts (Administrator, HR Manager, Payroll Officer, Accountant, Viewer)
- Standard Shifts (Day, Morning, Evening, Night)
- Departments & Designations
- Leave Types
- Statutory Rates (EPF 8%, 12%, ETF 3%)
- IRD APIT Tax Tables & Progressive Brackets
- Standard Salary Components & Statutory Contribution Mappings
- Deduction Categories
- Demonstration Employees for immediate verification
"""

from datetime import date
from .connection import DatabaseManager
from .schema import SCHEMA_SQL
from ..core.security import hash_password


def initialize_database():
    """Execute schema creation and initial seeding if database is empty."""
    with DatabaseManager.transaction() as cur:
        cur.executescript(SCHEMA_SQL)

    seed_default_data()


def seed_default_data():
    """Populate default records if not present."""
    # 1. Company Profile
    existing_companies = DatabaseManager.execute_query("SELECT id FROM companies LIMIT 1")
    if not existing_companies:
        sql = """
            INSERT INTO companies (
                name, registered_name, registration_number, address,
                phone, email, business_type, labour_reg_no,
                epf_employer_no, etf_remittance_ref, tin, bank_name,
                bank_branch, bank_account_no, payroll_contact_person, authorized_signatory
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        DatabaseManager.execute_insert(
            sql,
            (
                "Ceylon Business Solutions (Pvt) Ltd",
                "Ceylon Business Solutions Private Limited",
                "PV 00234589",
                "No. 45, Galle Road, Colombo 03, Sri Lanka",
                "+94 11 234 5678",
                "payroll@ceylonbiz.lk",
                "Private Limited Company",
                "LAB/COL/2020/451",
                "E/45892",
                "E/45892",  # Standard Sri Lankan ETF uses EPF Employer number
                "104589214-7000",
                "Commercial Bank of Ceylon PLC",
                "Kollupitiya Branch",
                "1002345890",
                "Mr. K. Perera (Head of HR)",
                "Mrs. M. Silva (Director - Finance)"
            )
        )

    # 2. Users
    existing_users = DatabaseManager.execute_query("SELECT id FROM users LIMIT 1")
    if not existing_users:
        users_to_seed = [
            ("admin", "System Administrator", "admin@ceylonbiz.lk", "admin123", "Administrator"),
            ("hrmanager", "Sunil Fernando (HR)", "hr@ceylonbiz.lk", "hr123", "HR Manager"),
            ("payroll", "Nimali Jayawardena", "payroll@ceylonbiz.lk", "pay123", "Payroll Officer"),
            ("accountant", "Rohan De Silva", "accounts@ceylonbiz.lk", "acc123", "Accountant"),
            ("viewer", "General Auditor", "audit@ceylonbiz.lk", "view123", "Viewer"),
        ]
        for uname, fname, email, pwd, role in users_to_seed:
            hashed, salt = hash_password(pwd)
            sql = "INSERT INTO users (username, full_name, email, password_hash, salt, role) VALUES (?, ?, ?, ?, ?, ?)"
            DatabaseManager.execute_insert(sql, (uname, fname, email, hashed, salt, role))

    # 3. Departments
    existing_depts = DatabaseManager.execute_query("SELECT id FROM departments LIMIT 1")
    if not existing_depts:
        depts = [
            ("Management", "MGMT", "Executive Management & Leadership"),
            ("Human Resources", "HR", "Personnel & Administration"),
            ("Finance & Accounts", "FIN", "Financial Operations & Payroll"),
            ("Information Technology", "IT", "Software & Systems Support"),
            ("Operations & Logistics", "OPS", "Supply Chain & Facilities"),
            ("Production & Factory", "PROD", "Manufacturing & Assembly"),
        ]
        for name, code, desc in depts:
            DatabaseManager.execute_insert("INSERT INTO departments (name, code, description) VALUES (?, ?, ?)", (name, code, desc))

    # 4. Designations
    existing_desigs = DatabaseManager.execute_query("SELECT id FROM designations LIMIT 1")
    if not existing_desigs:
        desigs = [
            (1, "Managing Director", "MD"),
            (1, "General Manager", "GM"),
            (2, "HR Executive", "HRE"),
            (2, "HR Assistant", "HRA"),
            (3, "Senior Accountant", "SA"),
            (3, "Payroll Officer", "PO"),
            (4, "Systems Engineer", "SE"),
            (4, "Software Developer", "DEV"),
            (5, "Operations Supervisor", "OS"),
            (6, "Factory Worker", "FW"),
            (6, "Machine Operator", "MO"),
        ]
        for dept_id, title, code in desigs:
            DatabaseManager.execute_insert("INSERT INTO designations (department_id, title, code) VALUES (?, ?, ?)", (dept_id, title, code))

    # 5. Shifts
    existing_shifts = DatabaseManager.execute_query("SELECT id FROM shifts LIMIT 1")
    if not existing_shifts:
        shifts = [
            ("Standard Day Shift", "08:00", "17:00", 60, 8.0, "17:00", 5, 1.5, 0),
            ("Morning Shift", "06:00", "14:00", 30, 8.0, "14:00", 5, 1.5, 0),
            ("Evening Shift", "14:00", "22:00", 30, 8.0, "22:00", 5, 1.5, 0),
            ("Night Shift (Overnight)", "22:00", "06:00", 30, 8.0, "06:00", 5, 1.5, 1),
        ]
        for name, start, end, brk, hrs, ot_start, grace, ot_m, overnight in shifts:
            sql = """
                INSERT INTO shifts (name, start_time, end_time, break_duration_minutes, paid_working_hours, ot_start_time, grace_period_minutes, ot_multiplier, is_overnight)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            DatabaseManager.execute_insert(sql, (name, start, end, brk, hrs, ot_start, grace, ot_m, overnight))

    # 6. Leave Types
    existing_leaves = DatabaseManager.execute_query("SELECT id FROM leave_types LIMIT 1")
    if not existing_leaves:
        leave_types = [
            ("Annual Leave", 14, 1, "Statutory annual leave entitlement"),
            ("Casual Leave", 7, 1, "Statutory casual leave entitlement"),
            ("Medical Leave", 14, 1, "Sick/medical leave entitlement"),
            ("No Pay Leave", 0, 0, "Unpaid absence / leave without pay"),
            ("Maternity Leave", 84, 1, "Statutory maternity benefit"),
        ]
        for name, days, is_paid, desc in leave_types:
            DatabaseManager.execute_insert("INSERT INTO leave_types (name, default_entitlement, is_paid, description) VALUES (?, ?, ?, ?)", (name, days, is_paid, desc))

    # 7. Salary Components
    existing_comps = DatabaseManager.execute_query("SELECT id FROM salary_components LIMIT 1")
    if not existing_comps:
        comps = [
            ("Basic Salary", "Earning", 1, 1, 1, 1, 1, "Base salary for service"),
            ("Cost of Living Allowance", "Allowance", 1, 1, 1, 1, 1, "Mandatory/Statutory COLA"),
            ("Attendance Allowance", "Allowance", 1, 1, 1, 1, 1, "Allowance for full monthly attendance"),
            ("Special Allowance", "Allowance", 1, 1, 1, 1, 1, "Designation-specific allowance"),
            ("Transport Allowance", "Allowance", 0, 1, 0, 0, 1, "Reimbursable/Fixed commute allowance"),
            ("Food Allowance", "Allowance", 1, 1, 0, 0, 1, "Monthly meal allowance"),
            ("Performance Incentive", "Incentive", 0, 1, 0, 0, 1, "Variable performance bonus"),
        ]
        for name, ctype, is_fixed, taxable, epf, etf, gross, desc in comps:
            sql = """
                INSERT INTO salary_components (name, component_type, is_fixed, is_taxable, is_epf_applicable, is_etf_applicable, is_gross_applicable, description)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """
            DatabaseManager.execute_insert(sql, (name, ctype, is_fixed, taxable, epf, etf, gross, desc))

    # 8. Deduction Categories
    existing_ded_cats = DatabaseManager.execute_query("SELECT id FROM deduction_categories LIMIT 1")
    if not existing_ded_cats:
        cats = [
            ("Advance Salary", "Salary advance taken during payroll period"),
            ("Employee Loan", "Company internal employee loan instalment"),
            ("Personal Loan", "Third-party or bank loan deduction"),
            ("No Pay Deduction", "Deduction for unauthorized absence or unpaid leave"),
            ("Late Deduction", "Automated minute-based deduction for tardiness"),
            ("Early Departure Deduction", "Deduction for unauthorized early departure"),
            ("Staff Welfare Society", "Monthly welfare society contribution"),
            ("Other Deductions", "Miscellaneous authorized deduction"),
        ]
        for name, desc in cats:
            DatabaseManager.execute_insert("INSERT INTO deduction_categories (name, description) VALUES (?, ?)", (name, desc))

    # 9. Statutory Rates
    existing_rates = DatabaseManager.execute_query("SELECT id FROM statutory_rates LIMIT 1")
    if not existing_rates:
        rates = [
            ("EPF (Employees' Provident Fund)", 0.08, 0.12, "2026-01-01", "Standard statutory EPF: Employee 8%, Employer 12%"),
            ("ETF (Employees' Trust Fund)", 0.00, 0.03, "2026-01-01", "Standard statutory ETF: Employer 3%, Employee 0%"),
        ]
        for name, emp_r, empr_r, eff_d, notes in rates:
            sql = "INSERT INTO statutory_rates (contribution_name, employee_rate, employer_rate, effective_date, notes) VALUES (?, ?, ?, ?, ?)"
            DatabaseManager.execute_insert(sql, (name, emp_r, empr_r, eff_d, notes))

    # 10. APIT Tax Tables
    existing_tax = DatabaseManager.execute_query("SELECT id FROM apit_tax_tables LIMIT 1")
    if not existing_tax:
        table_id = DatabaseManager.execute_insert(
            "INSERT INTO apit_tax_tables (tax_year, table_name, effective_date, description) VALUES (?, ?, ?, ?)",
            ("2026/2027", "Standard IRD Monthly Table (Regular Employment)", "2026-01-01", "Official Sri Lanka Inland Revenue progressive brackets")
        )
        brackets = [
            (1, "Personal Relief (0%)", 100000.00, 0.00),
            (2, "Bracket 1 (6%)", 41666.67, 0.06),
            (3, "Bracket 2 (12%)", 41666.67, 0.12),
            (4, "Bracket 3 (18%)", 41666.67, 0.18),
            (5, "Bracket 4 (24%)", 41666.67, 0.24),
            (6, "Bracket 5 (30%)", 41666.67, 0.30),
            (7, "Excess Above Threshold (36%)", 999999999.00, 0.36),
        ]
        for order, name, limit, rate in brackets:
            sql = "INSERT INTO apit_tax_brackets (table_id, bracket_order, slab_name, monthly_limit, tax_rate) VALUES (?, ?, ?, ?, ?)"
            DatabaseManager.execute_insert(sql, (table_id, order, name, limit, rate))

    # 11. Initial Sample Employees for Verification (Matches Test Cases 1-5)
    existing_emps = DatabaseManager.execute_query("SELECT id FROM employees LIMIT 1")
    if not existing_emps:
        sample_employees = [
            (
                "EMP-001", "Janith Navodya Rathnayake", "J. N. Rathnayake", "199412304589",
                "1994-05-12", "Male", "No. 12, Kandy Road, Kiribathgoda", "0771234567", "0719876543",
                "janith@ceylonbiz.lk", "2020-01-15", "Permanent", 4, 8, "Head Office", "Active",
                "EPF-00101", "2020-01-15", "ETF-00101", "Primary", 50000.00,
                "Commercial Bank of Ceylon", "Kiribathgoda", "J. N. Rathnayake", "8002345678", 1
            ),
            (
                "EMP-002", "Kasun Chamara Perera", "K. C. Perera", "198823405678",
                "1988-08-20", "Male", "No. 78, High Level Road, Nugegoda", "0712345678", "0778765432",
                "kasun@ceylonbiz.lk", "2018-03-01", "Permanent", 3, 5, "Head Office", "Active",
                "EPF-00102", "2018-03-01", "ETF-00102", "Primary", 120000.00,
                "Sampath Bank PLC", "Nugegoda", "K. C. Perera", "101234567890", 1
            ),
            (
                "EMP-003", "Sachini Nimasha Wickramasinghe", "S. N. Wickramasinghe", "199678901234",
                "1996-11-04", "Female", "No. 34, Station Road, Moratuwa", "0751234567", "0769876543",
                "sachini@ceylonbiz.lk", "2022-07-01", "Permanent", 2, 3, "Head Office", "Active",
                "EPF-00103", "2022-07-01", "ETF-00103", "Primary", 75000.00,
                "Bank of Ceylon", "Moratuwa", "S. N. Wickramasinghe", "70012345678", 1
            ),
            (
                "EMP-004", "Ruwan Tharaka Senanayake", "R. T. Senanayake", "199012345678",
                "1990-02-14", "Male", "No. 56, Negombo Road, Wattala", "0781234567", "0709876543",
                "ruwan@ceylonbiz.lk", "2023-02-01", "Permanent", 6, 11, "Factory Unit 1", "Active",
                "EPF-00104", "2023-02-01", "ETF-00104", "Primary", 45000.00,
                "Hatton National Bank", "Wattala", "R. T. Senanayake", "0456123456", 1
            ),
        ]
        sql_emp = """
            INSERT INTO employees (
                employee_number, full_name, name_with_initials, nic_number,
                date_of_birth, gender, address, contact_number, emergency_contact,
                email, date_joined, employment_type, department_id, designation_id,
                work_location, employment_status, epf_member_number, epf_membership_start_date,
                etf_member_number, apit_tax_status, basic_salary, bank_name,
                bank_branch, account_holder, bank_account_number, default_shift_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        for emp in sample_employees:
            DatabaseManager.execute_insert(sql_emp, emp)
