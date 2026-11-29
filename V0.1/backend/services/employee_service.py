import sqlite3
from typing import List, Dict, Any, Optional
from datetime import date
from ..database.connection import get_connection

class EmployeeService:
    @staticmethod
    def list_employees(search: Optional[str] = None, status: Optional[str] = None) -> List[Dict[str, Any]]:
        conn = get_connection()
        try:
            query = """
                SELECT e.*, s.name as shift_name, s.start_time, s.end_time
                FROM employees e
                LEFT JOIN shifts s ON e.shift_id = s.id
                WHERE 1=1
            """
            params = []
            if status and status.lower() != "all":
                query += " AND LOWER(e.employment_status) = LOWER(?)"
                params.append(status)
            if search and search.strip():
                s = f"%{search.strip().lower()}%"
                query += " AND (LOWER(e.employee_number) LIKE ? OR LOWER(e.full_name) LIKE ? OR LOWER(coalesce(e.nic_number, '')) LIKE ?)"
                params.extend([s, s, s])
            query += " ORDER BY e.employee_number ASC"
            rows = conn.execute(query, params).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    @staticmethod
    def get_employee(emp_id: int) -> Optional[Dict[str, Any]]:
        conn = get_connection()
        try:
            row = conn.execute("""
                SELECT e.*, s.name as shift_name, s.start_time, s.end_time
                FROM employees e
                LEFT JOIN shifts s ON e.shift_id = s.id
                WHERE e.id = ?
            """, (emp_id,)).fetchone()
            return dict(row) if row else None
        finally:
            conn.close()

    @staticmethod
    def add_employee(data: Dict[str, Any]) -> int:
        conn = get_connection()
        try:
            with conn:
                cur = conn.execute("""
                    INSERT INTO employees (
                        employee_number, full_name, name_with_initials, nic_number,
                        contact_number, address, designation, date_joined,
                        basic_salary, employment_status, shift_id,
                        epf_member_number, etf_member_number, bank_name,
                        bank_branch, bank_account_number
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    data.get("employee_number", "").strip(),
                    data.get("full_name", "").strip(),
                    data.get("name_with_initials") or data.get("full_name", "").strip(),
                    data.get("nic_number") or "",
                    data.get("contact_number") or "",
                    data.get("address") or "",
                    data.get("designation") or "",
                    data.get("date_joined") or date.today().isoformat(),
                    float(data.get("basic_salary") or 0.0),
                    data.get("employment_status") or "Active",
                    int(data.get("shift_id") or 1),
                    data.get("epf_member_number") or "",
                    data.get("etf_member_number") or "",
                    data.get("bank_name") or "",
                    data.get("bank_branch") or "",
                    data.get("bank_account_number") or ""
                ))
                return cur.lastrowid
        finally:
            conn.close()

    @staticmethod
    def update_employee(emp_id: int, data: Dict[str, Any]) -> bool:
        conn = get_connection()
        try:
            cur = conn.execute("SELECT * FROM employees WHERE id = ?", (emp_id,)).fetchone()
            if not cur:
                return False
            existing = dict(cur)
            merged = {**existing, **{k: v for k, v in data.items() if v is not None}}

            with conn:
                conn.execute("""
                    UPDATE employees SET
                        employee_number = ?, full_name = ?, name_with_initials = ?,
                        nic_number = ?, contact_number = ?, address = ?, designation = ?,
                        date_joined = ?, basic_salary = ?, employment_status = ?,
                        shift_id = ?, epf_member_number = ?, etf_member_number = ?,
                        bank_name = ?, bank_branch = ?, bank_account_number = ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (
                    str(merged.get("employee_number", "")).strip(),
                    str(merged.get("full_name", "")).strip(),
                    str(merged.get("name_with_initials") or merged.get("full_name", "")).strip(),
                    str(merged.get("nic_number") or ""),
                    str(merged.get("contact_number") or ""),
                    str(merged.get("address") or ""),
                    str(merged.get("designation") or ""),
                    str(merged.get("date_joined") or date.today().isoformat()),
                    float(merged.get("basic_salary") or 0.0),
                    str(merged.get("employment_status") or "Active"),
                    int(merged.get("shift_id") or 1),
                    str(merged.get("epf_member_number") or ""),
                    str(merged.get("etf_member_number") or ""),
                    str(merged.get("bank_name") or ""),
                    str(merged.get("bank_branch") or ""),
                    str(merged.get("bank_account_number") or ""),
                    emp_id
                ))
                return True
        finally:
            conn.close()

    @staticmethod
    def deactivate_employee(emp_id: int) -> bool:
        """Deactivates employee without deleting historical payroll and attendance data."""
        conn = get_connection()
        try:
            with conn:
                conn.execute("UPDATE employees SET employment_status = 'Inactive', updated_at = CURRENT_TIMESTAMP WHERE id = ?", (emp_id,))
                return True
        finally:
            conn.close()

    @staticmethod
    def delete_employee(emp_id: int) -> bool:
        """Deletes employee if no payroll runs exist for them; otherwise deactivates safely."""
        conn = get_connection()
        try:
            with conn:
                has_payroll = conn.execute(
                    "SELECT COUNT(*) as cnt FROM payroll_details WHERE employee_id = ?", (emp_id,)
                ).fetchone()["cnt"] > 0
                if has_payroll:
                    conn.execute("UPDATE employees SET employment_status = 'Inactive', updated_at = CURRENT_TIMESTAMP WHERE id = ?", (emp_id,))
                else:
                    conn.execute("DELETE FROM attendance WHERE employee_id = ?", (emp_id,))
                    conn.execute("DELETE FROM employee_deductions WHERE employee_id = ?", (emp_id,))
                    conn.execute("DELETE FROM employee_bonuses WHERE employee_id = ?", (emp_id,))
                    conn.execute("DELETE FROM employees WHERE id = ?", (emp_id,))
                return True
        finally:
            conn.close()

    @staticmethod
    def get_employee_history(emp_id: int) -> Dict[str, Any]:
        conn = get_connection()
        try:
            emp = conn.execute("SELECT * FROM employees WHERE id = ?", (emp_id,)).fetchone()
            if not emp:
                return {}
            # Attendance recent 30 entries
            att = conn.execute("""
                SELECT * FROM attendance WHERE employee_id = ? ORDER BY attendance_date DESC LIMIT 30
            """, (emp_id,)).fetchall()
            # Payroll details
            payroll = conn.execute("""
                SELECT pd.*, p.period_name, p.start_date, p.end_date
                FROM payroll_details pd
                JOIN payroll_runs pr ON pd.run_id = pr.id
                JOIN payroll_periods p ON pr.period_id = p.id
                WHERE pd.employee_id = ?
                ORDER BY p.start_date DESC
            """, (emp_id,)).fetchall()
            return {
                "employee": dict(emp),
                "attendance": [dict(a) for a in att],
                "payroll": [dict(p) for p in payroll]
            }
        finally:
            conn.close()
