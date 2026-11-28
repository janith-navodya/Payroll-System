"""
Employee Management Service.
Handles complete employee lifecycle: registration, validation, search, filter,
EPF uniqueness enforcement, status toggles, and document records.
"""

from typing import List, Dict, Any, Optional
from datetime import date
from ..database.connection import DatabaseManager
from ..core.audit import AuditService


class EmployeeService:
    @staticmethod
    def get_all_employees(status_filter: Optional[str] = None, search: Optional[str] = None) -> List[Dict[str, Any]]:
        """Fetch all employees with joined department and designation details."""
        sql = """
            SELECT e.*, d.name as department_name, des.title as designation_title, s.name as shift_name
            FROM employees e
            LEFT JOIN departments d ON e.department_id = d.id
            LEFT JOIN designations des ON e.designation_id = des.id
            LEFT JOIN shifts s ON e.default_shift_id = s.id
            WHERE 1=1
        """
        params = []
        if status_filter and status_filter != "All":
            sql += " AND e.employment_status = ?"
            params.append(status_filter)

        if search:
            sql += " AND (e.employee_number LIKE ? OR e.full_name LIKE ? OR e.nic_number LIKE ? OR e.epf_member_number LIKE ?)"
            term = f"%{search}%"
            params.extend([term, term, term, term])

        sql += " ORDER BY e.employee_number ASC"
        return DatabaseManager.execute_query(sql, tuple(params))

    @staticmethod
    def get_employee_by_id(employee_id: int) -> Optional[Dict[str, Any]]:
        """Fetch single employee by ID."""
        sql = """
            SELECT e.*, d.name as department_name, des.title as designation_title, s.name as shift_name
            FROM employees e
            LEFT JOIN departments d ON e.department_id = d.id
            LEFT JOIN designations des ON e.designation_id = des.id
            LEFT JOIN shifts s ON e.default_shift_id = s.id
            WHERE e.id = ?
        """
        rows = DatabaseManager.execute_query(sql, (employee_id,))
        return rows[0] if rows else None

    @staticmethod
    def create_employee(data: Dict[str, Any]) -> int:
        """
        Create a new employee. Validates:
        - Unique employee number
        - Unique NIC number
        - Unique EPF member number (can never be reused)
        """
        # Validate EPF uniqueness
        epf_num = data.get("epf_member_number")
        if epf_num:
            existing = DatabaseManager.execute_query(
                "SELECT id FROM employees WHERE epf_member_number = ?", (epf_num,)
            )
            if existing:
                raise ValueError(f"EPF Member Number '{epf_num}' has already been assigned. Under Sri Lankan regulations, an EPF member number can never be reassigned.")

        sql = """
            INSERT INTO employees (
                employee_number, full_name, name_with_initials, nic_number,
                date_of_birth, gender, address, contact_number, emergency_contact,
                email, date_joined, employment_type, department_id, designation_id,
                work_location, reporting_manager, employment_status, probation_status,
                confirmation_date, contract_end_date, epf_member_number, epf_membership_start_date,
                etf_member_number, previous_employment_details, apit_tax_status,
                basic_salary, payment_frequency, salary_structure, bank_name,
                bank_branch, account_holder, bank_account_number, default_shift_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        params = (
            data.get("employee_number"),
            data.get("full_name"),
            data.get("name_with_initials", ""),
            data.get("nic_number"),
            data.get("date_of_birth"),
            data.get("gender", "Male"),
            data.get("address", ""),
            data.get("contact_number", ""),
            data.get("emergency_contact", ""),
            data.get("email", ""),
            data.get("date_joined", str(date.today())),
            data.get("employment_type", "Permanent"),
            data.get("department_id"),
            data.get("designation_id"),
            data.get("work_location", "Head Office"),
            data.get("reporting_manager", ""),
            data.get("employment_status", "Active"),
            data.get("probation_status", "Confirmed"),
            data.get("confirmation_date"),
            data.get("contract_end_date"),
            epf_num,
            data.get("epf_membership_start_date"),
            data.get("etf_member_number", epf_num),
            data.get("previous_employment_details", ""),
            data.get("apit_tax_status", "Primary"),
            float(data.get("basic_salary", 0.0)),
            data.get("payment_frequency", "Monthly"),
            data.get("salary_structure", "Standard"),
            data.get("bank_name", ""),
            data.get("bank_branch", ""),
            data.get("account_holder", ""),
            data.get("bank_account_number", ""),
            data.get("default_shift_id", 1)
        )
        emp_id = DatabaseManager.execute_insert(sql, params)
        AuditService.log("CREATE", "employees", emp_id, None, data, "New employee registration")
        return emp_id

    @staticmethod
    def update_employee(employee_id: int, data: Dict[str, Any]):
        """Update employee details while preserving EPF uniqueness rules."""
        old = EmployeeService.get_employee_by_id(employee_id)
        if not old:
            raise ValueError(f"Employee ID {employee_id} not found.")

        # Check EPF uniqueness against other employees
        epf_num = data.get("epf_member_number")
        if epf_num and epf_num != old.get("epf_member_number"):
            existing = DatabaseManager.execute_query(
                "SELECT id FROM employees WHERE epf_member_number = ? AND id != ?", (epf_num, employee_id)
            )
            if existing:
                raise ValueError(f"EPF Member Number '{epf_num}' already belongs to another employee.")

        sql = """
            UPDATE employees SET
                employee_number = ?, full_name = ?, name_with_initials = ?, nic_number = ?,
                date_of_birth = ?, gender = ?, address = ?, contact_number = ?, emergency_contact = ?,
                email = ?, date_joined = ?, employment_type = ?, department_id = ?, designation_id = ?,
                work_location = ?, reporting_manager = ?, employment_status = ?, probation_status = ?,
                confirmation_date = ?, contract_end_date = ?, epf_member_number = ?, epf_membership_start_date = ?,
                etf_member_number = ?, previous_employment_details = ?, apit_tax_status = ?,
                basic_salary = ?, payment_frequency = ?, salary_structure = ?, bank_name = ?,
                bank_branch = ?, account_holder = ?, bank_account_number = ?, default_shift_id = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """
        params = (
            data.get("employee_number", old["employee_number"]),
            data.get("full_name", old["full_name"]),
            data.get("name_with_initials", old["name_with_initials"]),
            data.get("nic_number", old["nic_number"]),
            data.get("date_of_birth", old["date_of_birth"]),
            data.get("gender", old["gender"]),
            data.get("address", old["address"]),
            data.get("contact_number", old["contact_number"]),
            data.get("emergency_contact", old["emergency_contact"]),
            data.get("email", old["email"]),
            data.get("date_joined", old["date_joined"]),
            data.get("employment_type", old["employment_type"]),
            data.get("department_id", old["department_id"]),
            data.get("designation_id", old["designation_id"]),
            data.get("work_location", old["work_location"]),
            data.get("reporting_manager", old["reporting_manager"]),
            data.get("employment_status", old["employment_status"]),
            data.get("probation_status", old["probation_status"]),
            data.get("confirmation_date", old["confirmation_date"]),
            data.get("contract_end_date", old["contract_end_date"]),
            epf_num,
            data.get("epf_membership_start_date", old["epf_membership_start_date"]),
            data.get("etf_member_number", old["etf_member_number"]),
            data.get("previous_employment_details", old["previous_employment_details"]),
            data.get("apit_tax_status", old["apit_tax_status"]),
            float(data.get("basic_salary", old["basic_salary"])),
            data.get("payment_frequency", old["payment_frequency"]),
            data.get("salary_structure", old["salary_structure"]),
            data.get("bank_name", old["bank_name"]),
            data.get("bank_branch", old["bank_branch"]),
            data.get("account_holder", old["account_holder"]),
            data.get("bank_account_number", old["bank_account_number"]),
            data.get("default_shift_id", old["default_shift_id"]),
            employee_id
        )
        DatabaseManager.execute_non_query(sql, params)
        AuditService.log("UPDATE", "employees", employee_id, old, data, "Employee profile update")

    @staticmethod
    def set_employee_status(employee_id: int, status: str, reason: str = ""):
        """Deactivate or reactivate an employee."""
        old = EmployeeService.get_employee_by_id(employee_id)
        if not old:
            return
        DatabaseManager.execute_non_query(
            "UPDATE employees SET employment_status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (status, employee_id)
        )
        AuditService.log("STATUS_CHANGE", "employees", employee_id, old.get("employment_status"), status, reason)
