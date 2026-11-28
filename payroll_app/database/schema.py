"""
SQLite Database Schema for Sri Lankan Payroll & HR Management System.
Defines normalized tables, foreign keys, unique constraints, and indexes.
"""

SCHEMA_SQL = """
-- Companies
CREATE TABLE IF NOT EXISTS companies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    registered_name TEXT,
    registration_number TEXT,
    address TEXT,
    phone TEXT,
    email TEXT,
    logo_path TEXT,
    business_type TEXT,
    labour_reg_no TEXT,
    epf_employer_no TEXT,
    etf_remittance_ref TEXT,
    approved_provident_fund_no TEXT,
    tin TEXT,
    bank_name TEXT,
    bank_branch TEXT,
    bank_account_no TEXT,
    payroll_contact_person TEXT,
    authorized_signatory TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Users & Authentication
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    full_name TEXT NOT NULL,
    email TEXT,
    password_hash TEXT NOT NULL,
    salt TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'Viewer',
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP
);

-- Departments & Designations
CREATE TABLE IF NOT EXISTS departments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    code TEXT UNIQUE,
    description TEXT
);

CREATE TABLE IF NOT EXISTS designations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    department_id INTEGER,
    title TEXT NOT NULL,
    code TEXT,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE SET NULL
);

-- Shifts
CREATE TABLE IF NOT EXISTS shifts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    start_time TEXT NOT NULL, -- 'HH:MM'
    end_time TEXT NOT NULL,   -- 'HH:MM'
    break_duration_minutes INTEGER DEFAULT 60,
    paid_working_hours REAL DEFAULT 8.0,
    ot_start_time TEXT,
    grace_period_minutes INTEGER DEFAULT 5,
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
    nic_number TEXT UNIQUE NOT NULL,
    date_of_birth DATE,
    gender TEXT,
    address TEXT,
    contact_number TEXT,
    emergency_contact TEXT,
    email TEXT,
    date_joined DATE NOT NULL,
    employment_type TEXT DEFAULT 'Permanent', -- Permanent, Probation, Contract, Trainee, Casual
    department_id INTEGER,
    designation_id INTEGER,
    work_location TEXT DEFAULT 'Head Office',
    reporting_manager TEXT,
    employment_status TEXT DEFAULT 'Active', -- Active, Inactive, Resigned, Terminated, Retired
    probation_status TEXT DEFAULT 'Confirmed',
    confirmation_date DATE,
    contract_end_date DATE,
    resignation_date DATE,
    termination_date DATE,
    epf_member_number TEXT UNIQUE, -- EPF number can never be reassigned
    epf_membership_start_date DATE,
    etf_member_number TEXT,
    previous_employment_details TEXT,
    apit_tax_status TEXT DEFAULT 'Primary', -- Primary, Secondary, Exempt
    basic_salary REAL NOT NULL DEFAULT 0.0,
    payment_frequency TEXT DEFAULT 'Monthly',
    salary_structure TEXT DEFAULT 'Standard',
    bank_name TEXT,
    bank_branch TEXT,
    account_holder TEXT,
    bank_account_number TEXT,
    default_shift_id INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE SET NULL,
    FOREIGN KEY (designation_id) REFERENCES designations(id) ON DELETE SET NULL,
    FOREIGN KEY (default_shift_id) REFERENCES shifts(id) ON DELETE SET NULL
);

-- Rosters
CREATE TABLE IF NOT EXISTS rosters (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    roster_date DATE NOT NULL,
    shift_id INTEGER NOT NULL,
    notes TEXT,
    UNIQUE(employee_id, roster_date),
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE,
    FOREIGN KEY (shift_id) REFERENCES shifts(id) ON DELETE CASCADE
);

-- Attendance
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    attendance_date DATE NOT NULL,
    shift_id INTEGER,
    scheduled_in TEXT,
    actual_in TEXT,
    scheduled_out TEXT,
    actual_out TEXT,
    working_hours REAL DEFAULT 0.0,
    late_minutes INTEGER DEFAULT 0,
    early_departure_minutes INTEGER DEFAULT 0,
    ot_minutes INTEGER DEFAULT 0,
    holiday_ot_minutes INTEGER DEFAULT 0,
    attendance_status TEXT DEFAULT 'Present', -- Present, Absent, Half Day, Annual Leave, Casual Leave, Medical Leave, No Pay Leave, Holiday, Poya Day, Public Holiday, Weekend
    remarks TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(employee_id, attendance_date),
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE,
    FOREIGN KEY (shift_id) REFERENCES shifts(id) ON DELETE SET NULL
);

-- Leave Types and Leave Balances
CREATE TABLE IF NOT EXISTS leave_types (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL, -- Annual Leave, Casual Leave, Medical Leave, No Pay Leave, Maternity Leave
    default_entitlement INTEGER DEFAULT 14,
    is_paid INTEGER DEFAULT 1,
    description TEXT
);

CREATE TABLE IF NOT EXISTS leave_balances (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    leave_type_id INTEGER NOT NULL,
    year INTEGER NOT NULL,
    entitled_days REAL DEFAULT 0.0,
    taken_days REAL DEFAULT 0.0,
    balance_days REAL DEFAULT 0.0,
    UNIQUE(employee_id, leave_type_id, year),
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE,
    FOREIGN KEY (leave_type_id) REFERENCES leave_types(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS leave_applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    leave_type_id INTEGER NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    total_days REAL NOT NULL,
    reason TEXT,
    status TEXT DEFAULT 'Pending', -- Pending, Approved, Rejected, Cancelled
    approved_by TEXT,
    approved_at TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE,
    FOREIGN KEY (leave_type_id) REFERENCES leave_types(id) ON DELETE CASCADE
);

-- Payroll Periods
CREATE TABLE IF NOT EXISTS payroll_periods (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    working_days_divisor INTEGER DEFAULT 25,
    standard_working_hours REAL DEFAULT 8.0,
    ot_multiplier REAL DEFAULT 1.5,
    late_deduction_multiplier REAL DEFAULT 1.0,
    grace_period_minutes INTEGER DEFAULT 5,
    proration_method TEXT DEFAULT 'fixed_divisor', -- fixed_divisor, actual_calendar_days, actual_working_days
    status TEXT DEFAULT 'Draft', -- Draft, In Progress, Calculated, Pending Approval, Approved, Finalized, Paid, Reopened
    is_locked INTEGER DEFAULT 0,
    locked_at TIMESTAMP,
    locked_by TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Salary Components (Allowances & Earnings)
CREATE TABLE IF NOT EXISTS salary_components (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    component_type TEXT DEFAULT 'Earning', -- Earning, Allowance, Bonus, Incentive
    is_fixed INTEGER DEFAULT 1,
    is_taxable INTEGER DEFAULT 1,
    is_epf_applicable INTEGER DEFAULT 1,
    is_etf_applicable INTEGER DEFAULT 1,
    is_gross_applicable INTEGER DEFAULT 1,
    description TEXT
);

-- Deduction Categories
CREATE TABLE IF NOT EXISTS deduction_categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL, -- Advance Salary, Employee Loan, Personal Loan, No Pay Deduction, Late Deduction, Early Departure, Other
    description TEXT
);

-- Employee Deductions
CREATE TABLE IF NOT EXISTS employee_deductions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    category_id INTEGER NOT NULL,
    period_id INTEGER,
    amount REAL NOT NULL,
    deduction_date DATE NOT NULL,
    description TEXT,
    reference TEXT,
    remarks TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES deduction_categories(id) ON DELETE RESTRICT,
    FOREIGN KEY (period_id) REFERENCES payroll_periods(id) ON DELETE SET NULL
);

-- Loans and Advances
CREATE TABLE IF NOT EXISTS employee_loans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    loan_type TEXT DEFAULT 'Loan', -- Loan, Salary Advance
    loan_reference TEXT UNIQUE NOT NULL,
    loan_date DATE NOT NULL,
    original_amount REAL NOT NULL,
    monthly_instalment REAL NOT NULL,
    number_of_instalments INTEGER NOT NULL,
    outstanding_balance REAL NOT NULL,
    start_period_id INTEGER,
    end_period_id INTEGER,
    interest_rate REAL DEFAULT 0.0,
    status TEXT DEFAULT 'Active', -- Active, Completed, Suspended, Written Off
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE,
    FOREIGN KEY (start_period_id) REFERENCES payroll_periods(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS loan_repayments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    loan_id INTEGER NOT NULL,
    period_id INTEGER,
    repayment_date DATE NOT NULL,
    amount_paid REAL NOT NULL,
    balance_after REAL NOT NULL,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (loan_id) REFERENCES employee_loans(id) ON DELETE CASCADE,
    FOREIGN KEY (period_id) REFERENCES payroll_periods(id) ON DELETE SET NULL
);

-- Bonuses and Extra Allowances
CREATE TABLE IF NOT EXISTS employee_bonuses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    category_name TEXT NOT NULL, -- Attendance Bonus, Performance Bonus, New Year Bonus, Yearly Bonus, Festival Bonus, Transport Allowance, Special Allowance
    period_id INTEGER,
    amount REAL NOT NULL,
    bonus_date DATE NOT NULL,
    is_epf_applicable INTEGER DEFAULT 0,
    is_etf_applicable INTEGER DEFAULT 0,
    is_taxable INTEGER DEFAULT 1,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE,
    FOREIGN KEY (period_id) REFERENCES payroll_periods(id) ON DELETE SET NULL
);

-- Statutory Rates & APIT Tables
CREATE TABLE IF NOT EXISTS statutory_rates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    contribution_name TEXT UNIQUE NOT NULL,
    employee_rate REAL NOT NULL,
    employer_rate REAL NOT NULL,
    effective_date DATE NOT NULL,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS apit_tax_tables (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tax_year TEXT NOT NULL,
    table_name TEXT NOT NULL,
    effective_date DATE NOT NULL,
    description TEXT,
    is_active INTEGER DEFAULT 1
);

CREATE TABLE IF NOT EXISTS apit_tax_brackets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_id INTEGER NOT NULL,
    bracket_order INTEGER NOT NULL,
    slab_name TEXT NOT NULL,
    monthly_limit REAL NOT NULL,
    tax_rate REAL NOT NULL,
    FOREIGN KEY (table_id) REFERENCES apit_tax_tables(id) ON DELETE CASCADE
);

-- Payroll Runs & Details
CREATE TABLE IF NOT EXISTS payroll_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    period_id INTEGER NOT NULL,
    run_date DATE NOT NULL,
    status TEXT DEFAULT 'Draft', -- Draft, In Progress, Calculated, Pending Approval, Approved, Finalized, Paid, Reopened
    total_employees INTEGER DEFAULT 0,
    total_basic REAL DEFAULT 0.0,
    total_ot REAL DEFAULT 0.0,
    total_bonuses REAL DEFAULT 0.0,
    total_allowances REAL DEFAULT 0.0,
    total_gross REAL DEFAULT 0.0,
    total_late_deductions REAL DEFAULT 0.0,
    total_loans REAL DEFAULT 0.0,
    total_advances REAL DEFAULT 0.0,
    total_epf_employee REAL DEFAULT 0.0,
    total_apit REAL DEFAULT 0.0,
    total_employee_deductions REAL DEFAULT 0.0,
    total_net REAL DEFAULT 0.0,
    total_epf_employer REAL DEFAULT 0.0,
    total_etf_employer REAL DEFAULT 0.0,
    total_employer_statutory REAL DEFAULT 0.0,
    total_employer_cost REAL DEFAULT 0.0,
    created_by TEXT,
    approved_by TEXT,
    approved_at TIMESTAMP,
    finalized_at TIMESTAMP,
    is_locked INTEGER DEFAULT 0,
    reopen_reason TEXT,
    FOREIGN KEY (period_id) REFERENCES payroll_periods(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS payroll_details (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id INTEGER NOT NULL,
    employee_id INTEGER NOT NULL,
    basic_salary REAL NOT NULL,
    prorated_basic REAL NOT NULL,
    present_days INTEGER DEFAULT 0,
    absent_days INTEGER DEFAULT 0,
    leave_days INTEGER DEFAULT 0,
    late_minutes INTEGER DEFAULT 0,
    late_amount REAL DEFAULT 0.0,
    normal_ot_minutes INTEGER DEFAULT 0,
    holiday_ot_minutes INTEGER DEFAULT 0,
    ot_hours REAL DEFAULT 0.0,
    ot_rate REAL DEFAULT 0.0,
    ot_amount REAL DEFAULT 0.0,
    attendance_bonus REAL DEFAULT 0.0,
    other_bonuses REAL DEFAULT 0.0,
    allowances REAL DEFAULT 0.0,
    advance_deduction REAL DEFAULT 0.0,
    loan_deduction REAL DEFAULT 0.0,
    no_pay_deduction REAL DEFAULT 0.0,
    other_deductions REAL DEFAULT 0.0,
    epf_base REAL DEFAULT 0.0,
    etf_base REAL DEFAULT 0.0,
    epf_employee REAL DEFAULT 0.0,
    apit_tax REAL DEFAULT 0.0,
    total_employee_deductions REAL DEFAULT 0.0,
    gross_earnings REAL DEFAULT 0.0,
    net_salary REAL DEFAULT 0.0,
    epf_employer REAL DEFAULT 0.0,
    etf_employer REAL DEFAULT 0.0,
    total_employer_contributions REAL DEFAULT 0.0,
    total_employer_cost REAL DEFAULT 0.0,
    notes TEXT,
    UNIQUE(run_id, employee_id),
    FOREIGN KEY (run_id) REFERENCES payroll_runs(id) ON DELETE CASCADE,
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE RESTRICT
);

-- Bank Payments
CREATE TABLE IF NOT EXISTS bank_payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id INTEGER NOT NULL,
    employee_id INTEGER NOT NULL,
    bank_name TEXT,
    bank_branch TEXT,
    account_number TEXT,
    account_holder TEXT,
    net_salary REAL NOT NULL,
    payment_date DATE,
    payment_reference TEXT,
    payment_status TEXT DEFAULT 'Unpaid', -- Unpaid, Processing, Paid, Failed
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (run_id) REFERENCES payroll_runs(id) ON DELETE CASCADE,
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE RESTRICT
);

-- Final Settlements & Gratuity
CREATE TABLE IF NOT EXISTS final_settlements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    settlement_date DATE NOT NULL,
    reason TEXT NOT NULL, -- Resignation, Retirement, Termination, Contract End
    years_of_service INTEGER DEFAULT 0,
    last_drawn_basic REAL NOT NULL,
    gratuity_amount REAL DEFAULT 0.0,
    unpaid_salary REAL DEFAULT 0.0,
    leave_encashment REAL DEFAULT 0.0,
    outstanding_loans_deduction REAL DEFAULT 0.0,
    other_adjustments REAL DEFAULT 0.0,
    net_settlement_amount REAL NOT NULL,
    status TEXT DEFAULT 'Draft', -- Draft, Approved, Paid
    approved_by TEXT,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE RESTRICT
);

-- Audit Logs
CREATE TABLE IF NOT EXISTS audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_name TEXT NOT NULL,
    action TEXT NOT NULL,
    record_type TEXT NOT NULL,
    record_id TEXT,
    previous_value TEXT,
    new_value TEXT,
    reason TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Backups
CREATE TABLE IF NOT EXISTS backup_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    backup_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    backup_path TEXT NOT NULL,
    file_size_bytes INTEGER DEFAULT 0,
    backup_type TEXT DEFAULT 'Manual',
    status TEXT DEFAULT 'Success',
    notes TEXT
);

-- App Settings
CREATE TABLE IF NOT EXISTS app_settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    description TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for Speed & Performance
CREATE INDEX IF NOT EXISTS idx_employee_number ON employees(employee_number);
CREATE INDEX IF NOT EXISTS idx_employee_nic ON employees(nic_number);
CREATE INDEX IF NOT EXISTS idx_employee_epf ON employees(epf_member_number);
CREATE INDEX IF NOT EXISTS idx_attendance_emp_date ON attendance(employee_id, attendance_date);
CREATE INDEX IF NOT EXISTS idx_roster_emp_date ON rosters(employee_id, roster_date);
CREATE INDEX IF NOT EXISTS idx_payroll_details_run ON payroll_details(run_id);
CREATE INDEX IF NOT EXISTS idx_audit_created ON audit_logs(created_at);
"""
