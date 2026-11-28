import sqlite3
from typing import List, Dict, Any, Optional
from datetime import date
from ..database.connection import get_connection

class DeductionService:
    @staticmethod
    def list_deductions(
        period_id: Optional[int] = None,
        employee_id: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        conn = get_connection()
        try:
            query = """
                SELECT d.*, e.employee_number, e.full_name as employee_name, p.period_name
                FROM employee_deductions d
                JOIN employees e ON d.employee_id = e.id
                LEFT JOIN payroll_periods p ON d.period_id = p.id
                WHERE 1=1
            """
            params = []
            if period_id:
                query += " AND d.period_id = ?"
                params.append(period_id)
            if employee_id:
                query += " AND d.employee_id = ?"
                params.append(employee_id)
            query += " ORDER BY d.deduction_date DESC, d.id DESC"
            rows = conn.execute(query, params).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    @staticmethod
    def add_deduction(data: Dict[str, Any]) -> int:
        conn = get_connection()
        try:
            amount = float(data.get("amount") or 0.0)
            category = data.get("category", "Advance Money")
            total_loan = float(data.get("total_loan_amount") or 0.0)
            
            # If it's a loan installment and remaining balance isn't provided, calculate
            remaining = data.get("remaining_balance")
            if remaining is None:
                if category == "Loan Installments":
                    remaining = max(0.0, total_loan - amount)
                else:
                    remaining = 0.0
            else:
                remaining = float(remaining)

            # Check if category_id column exists
            cols = [r[1] for r in conn.execute("PRAGMA table_info(employee_deductions)").fetchall()]
            has_cat_id = "category_id" in cols

            with conn:
                if has_cat_id:
                    cur = conn.execute("""
                        INSERT INTO employee_deductions (
                            employee_id, period_id, category_id, category, amount,
                            deduction_date, description, reference_no,
                            total_loan_amount, remaining_balance
                        ) VALUES (?, ?, 1, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        int(data["employee_id"]),
                        int(data["period_id"]) if data.get("period_id") else None,
                        category,
                        amount,
                        data.get("deduction_date") or date.today().isoformat(),
                        data.get("description"),
                        data.get("reference_no"),
                        total_loan,
                        remaining
                    ))
                else:
                    cur = conn.execute("""
                        INSERT INTO employee_deductions (
                            employee_id, period_id, category, amount,
                            deduction_date, description, reference_no,
                            total_loan_amount, remaining_balance
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        int(data["employee_id"]),
                        int(data["period_id"]) if data.get("period_id") else None,
                        category,
                        amount,
                        data.get("deduction_date") or date.today().isoformat(),
                        data.get("description"),
                        data.get("reference_no"),
                        total_loan,
                        remaining
                    ))
                return cur.lastrowid
        finally:
            conn.close()

    @staticmethod
    def delete_deduction(deduction_id: int) -> bool:
        conn = get_connection()
        try:
            with conn:
                conn.execute("DELETE FROM employee_deductions WHERE id = ?", (deduction_id,))
                return True
        finally:
            conn.close()

    @staticmethod
    def get_period_deductions_map(period_id: int) -> Dict[int, Dict[str, float]]:
        """
        Returns {employee_id: {'advance': X, 'loan': Y, 'other': Z}} for a given period.
        """
        conn = get_connection()
        try:
            rows = conn.execute("""
                SELECT employee_id, category, sum(amount) as total_amt
                FROM employee_deductions
                WHERE period_id = ?
                GROUP BY employee_id, category
            """, (period_id,)).fetchall()

            res = {}
            for r in rows:
                emp_id = r["employee_id"]
                cat = r["category"]
                amt = float(r["total_amt"] or 0.0)
                if emp_id not in res:
                    res[emp_id] = {"advance": 0.0, "loan": 0.0, "other": 0.0}
                if "advance" in cat.lower():
                    res[emp_id]["advance"] += amt
                elif "loan" in cat.lower():
                    res[emp_id]["loan"] += amt
                else:
                    res[emp_id]["other"] += amt
            return res
        finally:
            conn.close()
