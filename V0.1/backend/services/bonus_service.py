import sqlite3
from typing import List, Dict, Any, Optional
from datetime import date
from ..database.connection import get_connection

class BonusService:
    @staticmethod
    def list_bonuses(
        period_id: Optional[int] = None,
        employee_id: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        conn = get_connection()
        try:
            query = """
                SELECT b.*, e.employee_number, e.full_name as employee_name, p.period_name
                FROM employee_bonuses b
                JOIN employees e ON b.employee_id = e.id
                LEFT JOIN payroll_periods p ON b.period_id = p.id
                WHERE 1=1
            """
            params = []
            if period_id:
                query += " AND b.period_id = ?"
                params.append(period_id)
            if employee_id:
                query += " AND b.employee_id = ?"
                params.append(employee_id)
            query += " ORDER BY b.effective_date DESC, b.id DESC"
            rows = conn.execute(query, params).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    @staticmethod
    def add_bonus(data: Dict[str, Any]) -> int:
        conn = get_connection()
        try:
            amount = float(data.get("amount") or 0.0)
            category = data.get("category", "Attendance Bonus")

            # Check if category_name, bonus_date columns exist
            cols = [r[1] for r in conn.execute("PRAGMA table_info(employee_bonuses)").fetchall()]
            has_cat_name = "category_name" in cols
            has_bonus_date = "bonus_date" in cols
            eff_date = data.get("effective_date") or date.today().isoformat()

            with conn:
                if has_cat_name and has_bonus_date:
                    cur = conn.execute("""
                        INSERT INTO employee_bonuses (
                            employee_id, period_id, category, category_name, amount,
                            effective_date, bonus_date, description
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        int(data["employee_id"]),
                        int(data["period_id"]) if data.get("period_id") else None,
                        category,
                        category,
                        amount,
                        eff_date,
                        eff_date,
                        data.get("description")
                    ))
                elif has_cat_name:
                    cur = conn.execute("""
                        INSERT INTO employee_bonuses (
                            employee_id, period_id, category, category_name, amount,
                            effective_date, description
                        ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (
                        int(data["employee_id"]),
                        int(data["period_id"]) if data.get("period_id") else None,
                        category,
                        category,
                        amount,
                        eff_date,
                        data.get("description")
                    ))
                else:
                    cur = conn.execute("""
                        INSERT INTO employee_bonuses (
                            employee_id, period_id, category, amount,
                            effective_date, description
                        ) VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        int(data["employee_id"]),
                        int(data["period_id"]) if data.get("period_id") else None,
                        category,
                        amount,
                        eff_date,
                        data.get("description")
                    ))
                return cur.lastrowid
        finally:
            conn.close()

    @staticmethod
    def delete_bonus(bonus_id: int) -> bool:
        conn = get_connection()
        try:
            with conn:
                conn.execute("DELETE FROM employee_bonuses WHERE id = ?", (bonus_id,))
                return True
        finally:
            conn.close()

    @staticmethod
    def get_period_bonuses_map(period_id: int) -> Dict[int, Dict[str, float]]:
        """
        Returns {employee_id: {'attendance_bonus': X, 'other_bonuses': Y, 'allowances': Z}}
        """
        conn = get_connection()
        try:
            rows = conn.execute("""
                SELECT employee_id, category, sum(amount) as total_amt
                FROM employee_bonuses
                WHERE period_id = ?
                GROUP BY employee_id, category
            """, (period_id,)).fetchall()

            res = {}
            for r in rows:
                emp_id = r["employee_id"]
                cat = r["category"]
                amt = float(r["total_amt"] or 0.0)
                if emp_id not in res:
                    res[emp_id] = {"attendance_bonus": 0.0, "other_bonuses": 0.0, "allowances": 0.0}
                if "attendance" in cat.lower():
                    res[emp_id]["attendance_bonus"] += amt
                elif "allowance" in cat.lower():
                    res[emp_id]["allowances"] += amt
                else:
                    res[emp_id]["other_bonuses"] += amt
            return res
        finally:
            conn.close()
