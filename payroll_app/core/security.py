"""
Security and Role-Based Access Control (RBAC).
Provides secure PBKDF2-HMAC-SHA256 password hashing, user session tracking,
and role permission validation.
"""

import hashlib
import os
import secrets
from typing import Set, Optional, Dict, Any

# Standard Roles
ROLE_ADMINISTRATOR = "Administrator"
ROLE_HR_MANAGER = "HR Manager"
ROLE_PAYROLL_OFFICER = "Payroll Officer"
ROLE_ACCOUNTANT = "Accountant"
ROLE_VIEWER = "Viewer"

# Permissions
PERM_EMPLOYEE_VIEW = "employee:view"
PERM_EMPLOYEE_EDIT = "employee:edit"
PERM_ATTENDANCE_VIEW = "attendance:view"
PERM_ATTENDANCE_EDIT = "attendance:edit"
PERM_SALARY_VIEW = "salary:view"
PERM_SALARY_EDIT = "salary:edit"
PERM_DEDUCTION_MANAGE = "deduction:manage"
PERM_LOAN_MANAGE = "loan:manage"
PERM_PAYROLL_CALCULATE = "payroll:calculate"
PERM_PAYROLL_APPROVE = "payroll:approve"
PERM_PAYROLL_FINALIZE = "payroll:finalize"
PERM_PAYROLL_REOPEN = "payroll:reopen"
PERM_REPORT_EXPORT = "report:export"
PERM_SETTINGS_MANAGE = "settings:manage"
PERM_BACKUP_RESTORE = "backup:restore"

ROLE_PERMISSIONS: Dict[str, Set[str]] = {
    ROLE_ADMINISTRATOR: {
        PERM_EMPLOYEE_VIEW, PERM_EMPLOYEE_EDIT,
        PERM_ATTENDANCE_VIEW, PERM_ATTENDANCE_EDIT,
        PERM_SALARY_VIEW, PERM_SALARY_EDIT,
        PERM_DEDUCTION_MANAGE, PERM_LOAN_MANAGE,
        PERM_PAYROLL_CALCULATE, PERM_PAYROLL_APPROVE,
        PERM_PAYROLL_FINALIZE, PERM_PAYROLL_REOPEN,
        PERM_REPORT_EXPORT, PERM_SETTINGS_MANAGE,
        PERM_BACKUP_RESTORE
    },
    ROLE_HR_MANAGER: {
        PERM_EMPLOYEE_VIEW, PERM_EMPLOYEE_EDIT,
        PERM_ATTENDANCE_VIEW, PERM_ATTENDANCE_EDIT,
        PERM_SALARY_VIEW, PERM_DEDUCTION_MANAGE,
        PERM_LOAN_MANAGE, PERM_REPORT_EXPORT
    },
    ROLE_PAYROLL_OFFICER: {
        PERM_EMPLOYEE_VIEW, PERM_ATTENDANCE_VIEW,
        PERM_SALARY_VIEW, PERM_SALARY_EDIT,
        PERM_DEDUCTION_MANAGE, PERM_LOAN_MANAGE,
        PERM_PAYROLL_CALCULATE, PERM_REPORT_EXPORT
    },
    ROLE_ACCOUNTANT: {
        PERM_EMPLOYEE_VIEW, PERM_SALARY_VIEW,
        PERM_PAYROLL_CALCULATE, PERM_PAYROLL_APPROVE,
        PERM_REPORT_EXPORT
    },
    ROLE_VIEWER: {
        PERM_EMPLOYEE_VIEW, PERM_ATTENDANCE_VIEW,
        PERM_REPORT_EXPORT
    }
}


def hash_password(password: str, salt: Optional[str] = None) -> tuple[str, str]:
    """Generate salted PBKDF2-HMAC-SHA256 password hash."""
    if not salt:
        salt = secrets.token_hex(16)
    key = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        iterations=100000
    )
    return key.hex(), salt


def verify_password(password: str, hashed: str, salt: str) -> bool:
    """Verify password against stored salt and hash."""
    test_hash, _ = hash_password(password, salt)
    return secrets.compare_digest(test_hash, hashed)


class UserSession:
    """Singleton session tracking current logged-in user and permissions."""
    _current_user: Optional[Dict[str, Any]] = None

    @classmethod
    def set_user(cls, user_data: Dict[str, Any]):
        cls._current_user = user_data

    @classmethod
    def get_user(cls) -> Optional[Dict[str, Any]]:
        return cls._current_user

    @classmethod
    def get_current_user(cls) -> Optional[Dict[str, Any]]:
        return cls._current_user


    @classmethod
    def clear(cls):
        cls._current_user = None

    @classmethod
    def has_permission(cls, permission: str) -> bool:
        if not cls._current_user:
            return False
        role = cls._current_user.get("role", ROLE_VIEWER)
        perms = ROLE_PERMISSIONS.get(role, set())
        return permission in perms

    @classmethod
    def is_admin(cls) -> bool:
        if not cls._current_user:
            return False
        return cls._current_user.get("role") == ROLE_ADMINISTRATOR
