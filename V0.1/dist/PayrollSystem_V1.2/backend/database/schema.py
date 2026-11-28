import sqlite3
from typing import Optional
from .connection import get_connection, create_pre_migration_backup

SCHEMA_SQL = """
-- Company Information
CREATE TABLE IF NOT EXISTS companies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    registered_name TEXT,
    registration_number TEXT,
    address TEXT,
    phone TEXT,
    email TEXT,
    epf_employer_no TEXT,
    etf_remittance_ref TEXT,
    bank_name TEXT,
    bank_branch TEXT,
    bank_account_no TEXT,
    payroll_currency TEXT DEFAULT 'LKR',
    currency_symbol TEXT DEFAULT 'Rs.',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Working Shifts / Schedules
CREATE TABLE IF NOT EXISTS shifts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    start_time TEXT NOT NULL DEFAULT '08:00',
    end_time TEXT NOT NULL DEFAULT '17:00',
    working_hours REAL DEFAULT 8.0,
    ot_start_time TEXT DEFAULT '17:00',
    ot_multiplier REAL DEFAULT 1.5,
    is_overnight INTEGER DEFAULT 0,
    is_active INTEGER DEFAULT 1
);

-- Employees
CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_number TEXT UNIQUE NOT NULL,
    full_name TEXT NOT NULL,
    name_with_initials TEXT,
    nic_number TEXT,
    contact_number TEXT,
    address TEXT,
    designation TEXT,
    date_joined DATE DEFAULT (date('now')),
    basic_salary REAL NOT NULL DEFAULT 0.0,
    employment_status TEXT NOT NULL DEFAULT 'Active', -- Active, Inactive, Resigned, Terminated
    shift_id INTEGER DEFAULT 1,
    epf_member_number TEXT,
    etf_member_number TEXT,
    bank_name TEXT,
    bank_branch TEXT,
    bank_account_number TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (shift_id) REFERENCES shifts(id) ON DELETE SET NULL
);

-- Daily Attendance
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    attendance_date DATE NOT NULL,
    in_time TEXT,
    out_time TEXT,
    working_hours REAL DEFAULT 0.0,
    late_minutes INTEGER DEFAULT 0,
    ot_hours REAL DEFAULT 0.0,
    attendance_status TEXT DEFAULT 'Present', -- Present, Absent, HalfDay, Leave, Holiday
    remarks TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(employee_id, attendance_date),
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE RESTRICT
);

-- Flexible Payroll Periods
CREATE TABLE IF NOT EXISTS payroll_periods (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    period_name TEXT NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    working_days_divisor INTEGER NOT NULL DEFAULT 25,
    standard_shift_hours REAL NOT NULL DEFAULT 8.0,
    ot_multiplier REAL NOT NULL DEFAULT 1.5,
    status TEXT NOT NULL DEFAULT 'Draft', -- Draft, Calculated, Approved, Paid
    approved_by TEXT,
    approved_at TIMESTAMP,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Deductions (Advance, Loan Installment, Other Deductions)
CREATE TABLE IF NOT EXISTS employee_deductions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    period_id INTEGER,
    category TEXT NOT NULL, -- 'Advance Money', 'Loan Installments', 'Other Deductions'
    amount REAL NOT NULL,
    deduction_date DATE DEFAULT (date('now')),
    description TEXT,
    reference_no TEXT,
    total_loan_amount REAL DEFAULT 0.0,
    remaining_balance REAL DEFAULT 0.0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE RESTRICT,
    FOREIGN KEY (period_id) REFERENCES payroll_periods(id) ON DELETE SET NULL
);

-- Bonuses and Allowances
CREATE TABLE IF NOT EXISTS employee_bonuses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    period_id INTEGER,
    category TEXT NOT NULL, -- 'Attendance Bonus', 'Other Bonus', 'Yearly Bonus', 'New Year Bonus', 'Special Bonus', 'Allowances'
    amount REAL NOT NULL,
    effective_date DATE DEFAULT (date('now')),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE RESTRICT,
    FOREIGN KEY (period_id) REFERENCES payroll_periods(id) ON DELETE SET NULL
);

-- Finalized Payroll Runs
CREATE TABLE IF NOT EXISTS payroll_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    period_id INTEGER UNIQUE NOT NULL,
    run_date DATE NOT NULL DEFAULT (date('now')),
    total_basic REAL DEFAULT 0.0,
    total_ot REAL DEFAULT 0.0,
    total_late_deductions REAL DEFAULT 0.0,
    total_bonuses REAL DEFAULT 0.0,
    total_allowances REAL DEFAULT 0.0,
    total_advances REAL DEFAULT 0.0,
    total_loans REAL DEFAULT 0.0,
    total_other_deductions REAL DEFAULT 0.0,
    total_employee_epf REAL DEFAULT 0.0,
    total_gross REAL DEFAULT 0.0,
    total_employee_deductions REAL DEFAULT 0.0,
    total_net REAL DEFAULT 0.0,
    total_employer_epf REAL DEFAULT 0.0,
    total_employer_etf REAL DEFAULT 0.0,
    total_employer_contributions REAL DEFAULT 0.0,
    total_statutory_contributions REAL DEFAULT 0.0,
    total_cost REAL DEFAULT 0.0,
    status TEXT NOT NULL DEFAULT 'Draft', -- Draft, Approved, Paid
    approved_by TEXT,
    approved_at TIMESTAMP,
    snapshot_json TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (period_id) REFERENCES payroll_periods(id) ON DELETE RESTRICT
);

-- Detailed Employee Payroll Sheet Record
CREATE TABLE IF NOT EXISTS payroll_details (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id INTEGER NOT NULL,
    employee_id INTEGER NOT NULL,
    employee_number TEXT NOT NULL,
    employee_name TEXT NOT NULL,
    basic_salary REAL NOT NULL,
    daily_rate REAL NOT NULL,
    hourly_rate REAL NOT NULL,
    minute_rate REAL NOT NULL,
    working_days_divisor INTEGER NOT NULL,
    shift_hours REAL NOT NULL,
    present_days INTEGER DEFAULT 0,
    absent_days INTEGER DEFAULT 0,
    late_minutes INTEGER DEFAULT 0,
    late_deduction REAL DEFAULT 0.0,
    ot_hours REAL DEFAULT 0.0,
    ot_rate REAL DEFAULT 0.0,
    ot_amount REAL DEFAULT 0.0,
    attendance_bonus REAL DEFAULT 0.0,
    other_bonuses REAL DEFAULT 0.0,
    allowances REAL DEFAULT 0.0,
    advance_deduction REAL DEFAULT 0.0,
    loan_deduction REAL DEFAULT 0.0,
    other_deductions REAL DEFAULT 0.0,
    gross_earnings REAL DEFAULT 0.0,
    epf_base REAL DEFAULT 0.0,
    employee_epf_rate REAL DEFAULT 0.08,
    employee_epf REAL DEFAULT 0.0,
    total_deductions REAL DEFAULT 0.0,
    net_salary REAL DEFAULT 0.0,
    employer_epf_rate REAL DEFAULT 0.12,
    employer_epf REAL DEFAULT 0.0,
    employer_etf_rate REAL DEFAULT 0.03,
    employer_etf REAL DEFAULT 0.0,
    total_contributions REAL DEFAULT 0.0,
    notes TEXT,
    UNIQUE(run_id, employee_id),
    FOREIGN KEY (run_id) REFERENCES payroll_runs(id) ON DELETE CASCADE,
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE RESTRICT
);

-- App Settings (Key-Value)
CREATE TABLE IF NOT EXISTS app_settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    description TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Backups Log
CREATE TABLE IF NOT EXISTS backup_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    backup_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    backup_path TEXT NOT NULL,
    file_size_bytes INTEGER DEFAULT 0,
    backup_type TEXT DEFAULT 'Manual',
    status TEXT DEFAULT 'Success',
    notes TEXT
);

-- Audit Trail
CREATE TABLE IF NOT EXISTS audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    action TEXT NOT NULL,
    entity_name TEXT NOT NULL,
    entity_id TEXT,
    details TEXT,
    user_name TEXT DEFAULT 'System',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_emp_num ON employees(employee_number);
CREATE INDEX IF NOT EXISTS idx_att_emp_date ON attendance(employee_id, attendance_date);
CREATE INDEX IF NOT EXISTS idx_payroll_det_run ON payroll_details(run_id);
"""

DEFAULT_SETTINGS = {
    "company_name": "Ceylon Business Solutions (Pvt) Ltd",
    "company_registered_name": "Ceylon Business Solutions Private Limited",
    "company_registration_no": "PV 00234589",
    "company_address": "No. 45, Galle Road, Colombo 03, Sri Lanka",
    "company_phone": "+94 11 234 5678",
    "company_epf_no": "E/45892",
    "payroll_currency": "LKR",
    "currency_symbol": "Rs.",
    "standard_start_time": "08:00",
    "standard_end_time": "17:00",
    "standard_shift_hours": "8.0",
    "standard_working_days": "Monday to Sunday",
    "overtime_multiplier": "1.5",
    "default_working_days_divisor": "25",
    "employee_epf_percentage": "8.0",
    "employer_epf_percentage": "12.0",
    "employer_etf_percentage": "3.0",
    "statutory_calculation_mode": "statutory_sri_lanka", # or 'custom'
    "custom_employee_etf_percentage": "8.0",
    "custom_employer_etf_percentage": "12.0",
    "custom_epf_percentage": "3.0",
    "salary_rounding_mode": "ROUND_HALF_UP"
}

def init_database(db_path: Optional[str] = None):
    """Initializes schema, ensures columns exist, and seeds defaults safely."""
    create_pre_migration_backup("init_migration")
    conn = get_connection(db_path)
    try:
        with conn:
            conn.executescript(SCHEMA_SQL)
            
            # Seed default shifts if empty
            shifts_cnt = conn.execute("SELECT count(*) FROM shifts").fetchone()[0]
            if shifts_cnt == 0:
                conn.execute("""
                    INSERT INTO shifts (id, name, start_time, end_time, working_hours, ot_start_time, ot_multiplier, is_active)
                    VALUES (1, 'Standard Day Shift (8:00 AM - 5:00 PM)', '08:00', '17:00', 8.0, '17:00', 1.5, 1)
                """)

            # Seed default company if empty
            comp_cnt = conn.execute("SELECT count(*) FROM companies").fetchone()[0]
            if comp_cnt == 0:
                conn.execute("""
                    INSERT INTO companies (id, name, registered_name, registration_number, address, phone, epf_employer_no)
                    VALUES (1, 'Ceylon Business Solutions (Pvt) Ltd', 'Ceylon Business Solutions Private Limited', 'PV 00234589', 'No. 45, Galle Road, Colombo 03, Sri Lanka', '+94 11 234 5678', 'E/45892')
                """)

            # Seed settings
            for k, v in DEFAULT_SETTINGS.items():
                conn.execute("INSERT OR IGNORE INTO app_settings (key, value) VALUES (?, ?)", (k, v))
                
            # Ensure required columns in employees (migration check)
            emp_cols = [r[1] for r in conn.execute("PRAGMA table_info(employees)").fetchall()]
            if "employment_status" not in emp_cols:
                conn.execute("ALTER TABLE employees ADD COLUMN employment_status TEXT DEFAULT 'Active'")
            if "shift_id" not in emp_cols:
                conn.execute("ALTER TABLE employees ADD COLUMN shift_id INTEGER DEFAULT 1")
            if "designation" not in emp_cols:
                conn.execute("ALTER TABLE employees ADD COLUMN designation TEXT")
                
            # Ensure required columns in payroll_periods
            period_cols = [r[1] for r in conn.execute("PRAGMA table_info(payroll_periods)").fetchall()]
            if "period_name" not in period_cols:
                conn.execute("ALTER TABLE payroll_periods ADD COLUMN period_name TEXT")
                if "name" in period_cols:
                    conn.execute("UPDATE payroll_periods SET period_name = name WHERE period_name IS NULL")
            if "name" not in period_cols:
                conn.execute("ALTER TABLE payroll_periods ADD COLUMN name TEXT")
                conn.execute("UPDATE payroll_periods SET name = period_name WHERE name IS NULL")
            if "standard_shift_hours" not in period_cols:
                conn.execute("ALTER TABLE payroll_periods ADD COLUMN standard_shift_hours REAL DEFAULT 8.0")
                if "standard_working_hours" in period_cols:
                    conn.execute("UPDATE payroll_periods SET standard_shift_hours = standard_working_hours WHERE standard_shift_hours IS NULL")
            if "notes" not in period_cols:
                conn.execute("ALTER TABLE payroll_periods ADD COLUMN notes TEXT")
            if "approved_by" not in period_cols:
                conn.execute("ALTER TABLE payroll_periods ADD COLUMN approved_by TEXT")
            if "approved_at" not in period_cols:
                conn.execute("ALTER TABLE payroll_periods ADD COLUMN approved_at TIMESTAMP")

            # Ensure required columns in attendance
            att_cols = [r[1] for r in conn.execute("PRAGMA table_info(attendance)").fetchall()]
            if "in_time" not in att_cols:
                conn.execute("ALTER TABLE attendance ADD COLUMN in_time TEXT")
            if "out_time" not in att_cols:
                conn.execute("ALTER TABLE attendance ADD COLUMN out_time TEXT")
            if "ot_hours" not in att_cols:
                conn.execute("ALTER TABLE attendance ADD COLUMN ot_hours REAL DEFAULT 0.0")
            if "updated_at" not in att_cols:
                conn.execute("ALTER TABLE attendance ADD COLUMN updated_at TIMESTAMP")
            if "actual_in" in att_cols:
                conn.execute("UPDATE attendance SET in_time = actual_in WHERE in_time IS NULL AND actual_in IS NOT NULL")
                conn.execute("UPDATE attendance SET out_time = actual_out WHERE out_time IS NULL AND actual_out IS NOT NULL")
                if "ot_minutes" in att_cols:
                    conn.execute("UPDATE attendance SET ot_hours = round(ot_minutes / 60.0, 2) WHERE ot_hours = 0.0 AND ot_minutes > 0")

            # Ensure required columns in employee_deductions
            ded_cols = [r[1] for r in conn.execute("PRAGMA table_info(employee_deductions)").fetchall()]
            if "category" not in ded_cols:
                conn.execute("ALTER TABLE employee_deductions ADD COLUMN category TEXT DEFAULT 'Advance Money'")
            if "total_loan_amount" not in ded_cols:
                conn.execute("ALTER TABLE employee_deductions ADD COLUMN total_loan_amount REAL DEFAULT 0.0")
            if "remaining_balance" not in ded_cols:
                conn.execute("ALTER TABLE employee_deductions ADD COLUMN remaining_balance REAL DEFAULT 0.0")
            if "reference_no" not in ded_cols:
                conn.execute("ALTER TABLE employee_deductions ADD COLUMN reference_no TEXT")

            # Ensure required columns in employee_bonuses
            bon_cols = [r[1] for r in conn.execute("PRAGMA table_info(employee_bonuses)").fetchall()]
            if "category" not in bon_cols:
                conn.execute("ALTER TABLE employee_bonuses ADD COLUMN category TEXT DEFAULT 'Attendance Bonus'")
                if "category_name" in bon_cols:
                    conn.execute("UPDATE employee_bonuses SET category = category_name WHERE category IS NULL")
            if "category_name" not in bon_cols:
                conn.execute("ALTER TABLE employee_bonuses ADD COLUMN category_name TEXT DEFAULT 'Attendance Bonus'")
            if "effective_date" not in bon_cols:
                conn.execute("ALTER TABLE employee_bonuses ADD COLUMN effective_date DATE")
                if "bonus_date" in bon_cols:
                    conn.execute("UPDATE employee_bonuses SET effective_date = bonus_date WHERE effective_date IS NULL")

            # Ensure required columns in audit_logs
            audit_cols = [r[1] for r in conn.execute("PRAGMA table_info(audit_logs)").fetchall()]
            if "entity_name" not in audit_cols:
                conn.execute("ALTER TABLE audit_logs ADD COLUMN entity_name TEXT")
            if "entity_id" not in audit_cols:
                conn.execute("ALTER TABLE audit_logs ADD COLUMN entity_id TEXT")
            if "details" not in audit_cols:
                conn.execute("ALTER TABLE audit_logs ADD COLUMN details TEXT")

            # Ensure required columns in payroll_runs
            run_cols = [r[1] for r in conn.execute("PRAGMA table_info(payroll_runs)").fetchall()]
            for col_name, col_type in [
                ("total_employee_epf", "REAL DEFAULT 0.0"),
                ("total_epf_employee", "REAL DEFAULT 0.0"),
                ("total_employer_epf", "REAL DEFAULT 0.0"),
                ("total_epf_employer", "REAL DEFAULT 0.0"),
                ("total_employer_etf", "REAL DEFAULT 0.0"),
                ("total_etf_employer", "REAL DEFAULT 0.0"),
                ("total_other_deductions", "REAL DEFAULT 0.0"),
                ("total_employer_contributions", "REAL DEFAULT 0.0"),
                ("total_employer_statutory", "REAL DEFAULT 0.0"),
                ("total_statutory_contributions", "REAL DEFAULT 0.0"),
                ("total_cost", "REAL DEFAULT 0.0"),
                ("total_employer_cost", "REAL DEFAULT 0.0"),
                ("total_employees", "INTEGER DEFAULT 0"),
                ("snapshot_json", "TEXT")
            ]:
                if col_name not in run_cols:
                    conn.execute(f"ALTER TABLE payroll_runs ADD COLUMN {col_name} {col_type}")

            # Ensure required columns in payroll_details
            det_cols = [r[1] for r in conn.execute("PRAGMA table_info(payroll_details)").fetchall()]
            for col_name, col_type in [
                ("employee_number", "TEXT DEFAULT ''"),
                ("employee_name", "TEXT DEFAULT ''"),
                ("daily_rate", "REAL DEFAULT 0.0"),
                ("hourly_rate", "REAL DEFAULT 0.0"),
                ("minute_rate", "REAL DEFAULT 0.0"),
                ("working_days_divisor", "INTEGER DEFAULT 25"),
                ("shift_hours", "REAL DEFAULT 8.0"),
                ("late_deduction", "REAL DEFAULT 0.0"),
                ("late_amount", "REAL DEFAULT 0.0"),
                ("employee_epf_rate", "REAL DEFAULT 0.08"),
                ("employee_epf", "REAL DEFAULT 0.0"),
                ("epf_employee", "REAL DEFAULT 0.0"),
                ("employer_epf_rate", "REAL DEFAULT 0.12"),
                ("employer_epf", "REAL DEFAULT 0.0"),
                ("epf_employer", "REAL DEFAULT 0.0"),
                ("employer_etf_rate", "REAL DEFAULT 0.03"),
                ("employer_etf", "REAL DEFAULT 0.0"),
                ("etf_employer", "REAL DEFAULT 0.0"),
                ("total_deductions", "REAL DEFAULT 0.0"),
                ("total_employee_deductions", "REAL DEFAULT 0.0"),
                ("total_contributions", "REAL DEFAULT 0.0"),
                ("total_employer_contributions", "REAL DEFAULT 0.0"),
                ("prorated_basic", "REAL DEFAULT 0.0")
            ]:
                if col_name not in det_cols:
                    conn.execute(f"ALTER TABLE payroll_details ADD COLUMN {col_name} {col_type}")
                
    finally:
        conn.close()
