"""
Application Configuration and Constants.
Provides file paths, standard settings, and data directories.
Stores SQLite database and backups in %APPDATA%/SriLankanPayroll for offline durability,
with fallback to local writable workspace directory if AppData is restricted.
"""

import os
import sys
from pathlib import Path

# Application Metadata
APP_NAME = "Sri Lankan Payroll & HR Management System"
APP_CODE = "SL_PAYROLL_HR"
APP_VERSION = "1.0.0"
COMPANY_DEFAULT_NAME = "Ceylon Business Solutions (Pvt) Ltd"

def _resolve_appdata_dir() -> Path:
    """Find a guaranteed writable location for SQLite DB, backups, and reports."""
    candidates = []
    # 1. Environment APPDATA
    if "APPDATA" in os.environ:
        candidates.append(Path(os.environ["APPDATA"]) / "SriLankanPayroll")
    # 2. User home
    candidates.append(Path.home() / ".srilankanpayroll")
    # 3. Local working directory / portable mode
    candidates.append(Path(sys.executable).parent / "data" if getattr(sys, 'frozen', False) else Path.cwd() / ".payroll_data")

    for path in candidates:
        try:
            path.mkdir(parents=True, exist_ok=True)
            # Test write access
            test_file = path / ".write_test"
            test_file.write_text("ok")
            test_file.unlink()
            return path
        except Exception:
            continue
    # Fallback to current directory
    local = Path.cwd() / ".payroll_data"
    local.mkdir(parents=True, exist_ok=True)
    return local

APPDATA_DIR = _resolve_appdata_dir()

# Subdirectories
DATABASE_DIR = APPDATA_DIR / "data"
DATABASE_DIR.mkdir(parents=True, exist_ok=True)

BACKUP_DIR = APPDATA_DIR / "backups"
BACKUP_DIR.mkdir(parents=True, exist_ok=True)

REPORTS_DIR = APPDATA_DIR / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

PAYSLIPS_DIR = APPDATA_DIR / "payslips"
PAYSLIPS_DIR.mkdir(parents=True, exist_ok=True)

EXPORTS_DIR = APPDATA_DIR / "exports"
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

DOCUMENTS_DIR = APPDATA_DIR / "documents"
DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)

# Database path
DEFAULT_DB_PATH = DATABASE_DIR / "payroll.db"
DATABASE_URL = f"sqlite:///{DEFAULT_DB_PATH.as_posix()}"

# Statutory Constants for Sri Lanka (Defaults)
DEFAULT_EPF_EMPLOYEE_RATE = 0.08    # 8%
DEFAULT_EPF_EMPLOYER_RATE = 0.12    # 12%
DEFAULT_ETF_EMPLOYER_RATE = 0.03    # 3%

# Salary Engine Defaults
DEFAULT_WORKING_DAYS_DIVISOR = 25
DEFAULT_WORKING_HOURS_PER_DAY = 8
DEFAULT_OT_MULTIPLIER = 1.5
DEFAULT_DOUBLE_OT_MULTIPLIER = 2.0
DEFAULT_LATE_DEDUCTION_MULTIPLIER = 1.0
DEFAULT_GRACE_PERIOD_MINUTES = 5

# Shift Defaults
DEFAULT_SHIFT_START = "08:00"
DEFAULT_SHIFT_END = "17:00"

# Currency
CURRENCY_CODE = "LKR"
CURRENCY_SYMBOL = "Rs."

def format_currency(value) -> str:
    """Format decimal/float value as Sri Lankan Rupees: Rs. 50,000.00"""
    if value is None:
        return f"{CURRENCY_SYMBOL} 0.00"
    try:
        val = float(value)
        return f"{CURRENCY_SYMBOL} {val:,.2f}"
    except (ValueError, TypeError):
        return f"{CURRENCY_SYMBOL} 0.00"
