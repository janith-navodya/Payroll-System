import json
from decimal import Decimal
from typing import List, Dict, Any, Optional
from datetime import datetime
from ..database.connection import get_connection
from ..engines.salary_engine import SalaryEngine, to_decimal, round_currency
from ..engines.statutory_engine import StatutoryEngine
from .attendance_service import AttendanceService
from .deduction_service import DeductionService
from .bonus_service import BonusService

class PayrollService:
    @staticmethod
    def calculate_payroll_preview(period_id: int) -> Dict[str, Any]:
        """
        Executes complete payroll calculation pipeline for a period without finalizing.
        Returns detailed salary sheet rows and company totals.
        """
        conn = get_connection()
        try:
            # 1. Load Period
            period = conn.execute("SELECT * FROM payroll_periods WHERE id = ?", (period_id,)).fetchone()
            if not period:
                raise ValueError(f"Payroll period {period_id} not found.")

            working_days = period["working_days_divisor"] or 25
            shift_hours = period["standard_shift_hours"] or 8.0
            ot_multiplier = period["ot_multiplier"] or 1.5

            # 2. Load Settings for statutory rates
            settings_rows = conn.execute("SELECT key, value FROM app_settings").fetchall()
            settings = {r["key"]: r["value"] for r in settings_rows}

            emp_epf_rate = Decimal(str(settings.get("employee_epf_percentage", "8.0"))) / Decimal("100")
            empr_epf_rate = Decimal(str(settings.get("employer_epf_percentage", "12.0"))) / Decimal("100")
            empr_etf_rate = Decimal(str(settings.get("employer_etf_percentage", "3.0"))) / Decimal("100")
            is_custom = settings.get("statutory_calculation_mode") == "custom"

            salary_engine = SalaryEngine(
                working_days_divisor=working_days,
                standard_shift_hours=shift_hours,
                ot_multiplier=ot_multiplier
            )

            statutory_engine = StatutoryEngine(
                employee_epf_rate=emp_epf_rate,
                employer_epf_rate=empr_epf_rate,
                employer_etf_rate=empr_etf_rate,
                is_custom_mode=is_custom,
                custom_employee_etf_rate=Decimal(str(settings.get("custom_employee_etf_percentage", "8.0"))) / Decimal("100"),
                custom_employer_etf_rate=Decimal(str(settings.get("custom_employer_etf_percentage", "12.0"))) / Decimal("100"),
                custom_epf_rate=Decimal(str(settings.get("custom_epf_percentage", "3.0"))) / Decimal("100")
            )

            # 3. Load Active Employees
            employees = conn.execute("""
                SELECT id, employee_number, full_name, basic_salary, designation, employment_status
                FROM employees
                WHERE employment_status = 'Active'
                ORDER BY employee_number ASC
            """).fetchall()

            # 4. Load attendance totals for date range
            att_totals = AttendanceService.get_period_totals(period["start_date"], period["end_date"])

            # 5. Load deductions and bonuses maps
            deductions_map = DeductionService.get_period_deductions_map(period_id)
            bonuses_map = BonusService.get_period_bonuses_map(period_id)

            rows = []
            totals = {
                "total_basic": Decimal("0.00"),
                "total_ot": Decimal("0.00"),
                "total_late_deductions": Decimal("0.00"),
                "total_attendance_bonus": Decimal("0.00"),
                "total_other_bonuses": Decimal("0.00"),
                "total_allowances": Decimal("0.00"),
                "total_gross": Decimal("0.00"),
                "total_advances": Decimal("0.00"),
                "total_loans": Decimal("0.00"),
                "total_other_deductions": Decimal("0.00"),
                "total_employee_epf": Decimal("0.00"),
                "total_employee_deductions": Decimal("0.00"),
                "total_net": Decimal("0.00"),
                "total_employer_epf": Decimal("0.00"),
                "total_employer_etf": Decimal("0.00"),
                "total_employer_contributions": Decimal("0.00"),
                "total_contributions": Decimal("0.00")
            }

            for emp in employees:
                emp_id = emp["id"]
                basic = to_decimal(emp["basic_salary"] or 0.0)

                rates = salary_engine.calculate_rates(basic)

                # Attendance values
                att = att_totals.get(emp_id, {"present_days": 0, "total_late_minutes": 0, "total_ot_hours": 0.0})
                present_days = att["present_days"]
                absent_days = max(0, working_days - present_days)
                late_mins = att["total_late_minutes"]
                ot_hrs = att["total_ot_hours"]

                # Calculations
                late_deduction = salary_engine.calculate_late_deduction(basic, late_mins)
                ot_calc = salary_engine.calculate_overtime(basic, ot_hrs)
                ot_amount = ot_calc["ot_payment"]
                ot_rate = ot_calc["ot_rate"]

                # Bonuses
                emp_bonuses = bonuses_map.get(emp_id, {"attendance_bonus": 0.0, "other_bonuses": 0.0, "allowances": 0.0})
                att_bonus = round_currency(emp_bonuses["attendance_bonus"])
                other_bonus = round_currency(emp_bonuses["other_bonuses"])
                allowance = round_currency(emp_bonuses["allowances"])

                # Gross Earnings = Basic + OT Amount + Bonuses + Allowances
                gross_earnings = round_currency(basic + ot_amount + att_bonus + other_bonus + allowance)

                # Deductions
                emp_deductions = deductions_map.get(emp_id, {"advance": 0.0, "loan": 0.0, "other": 0.0})
                advance = round_currency(emp_deductions["advance"])
                loan = round_currency(emp_deductions["loan"])
                other_ded = round_currency(emp_deductions["other"])

                # Statutory Contributions (EPF Base typically Basic Salary or Basic + Allowances)
                stat = statutory_engine.calculate_contributions(basic)
                emp_epf = stat["employee_epf"]
                empr_epf = stat["employer_epf"]
                empr_etf = stat["employer_etf"]

                # Total Employee Deductions = Late + Advance + Loan + Other + Employee EPF
                tot_employee_deductions = round_currency(late_deduction + advance + loan + other_ded + emp_epf)

                # Net Salary = Gross Earnings - Total Employee Deductions
                net_salary = round_currency(gross_earnings - tot_employee_deductions)

                # Total Contributions = Employee EPF + Employer EPF + Employer ETF
                tot_contributions = round_currency(emp_epf + empr_epf + empr_etf)

                row_dict = {
                    "employee_id": emp_id,
                    "employee_number": emp["employee_number"],
                    "employee_name": emp["full_name"],
                    "designation": emp["designation"] or "",
                    "basic_salary": float(basic),
                    "daily_rate": float(rates["daily_rate"]),
                    "hourly_rate": float(rates["hourly_rate"]),
                    "minute_rate": float(rates["minute_rate"]),
                    "working_days_divisor": working_days,
                    "shift_hours": shift_hours,
                    "present_days": present_days,
                    "absent_days": absent_days,
                    "late_minutes": late_mins,
                    "late_deduction": float(late_deduction),
                    "ot_hours": float(ot_hrs),
                    "ot_rate": float(ot_rate),
                    "ot_amount": float(ot_amount),
                    "attendance_bonus": float(att_bonus),
                    "other_bonuses": float(other_bonus),
                    "allowances": float(allowance),
                    "gross_earnings": float(gross_earnings),
                    "advance_deduction": float(advance),
                    "loan_deduction": float(loan),
                    "other_deductions": float(other_ded),
                    "epf_base": float(basic),
                    "employee_epf_rate": float(emp_epf_rate),
                    "employee_epf": float(emp_epf),
                    "total_deductions": float(tot_employee_deductions),
                    "net_salary": float(net_salary),
                    "employer_epf_rate": float(empr_epf_rate),
                    "employer_epf": float(empr_epf),
                    "employer_etf_rate": float(empr_etf_rate),
                    "employer_etf": float(empr_etf),
                    "total_contributions": float(tot_contributions)
                }
                rows.append(row_dict)

                # Accumulate totals
                totals["total_basic"] += basic
                totals["total_ot"] += ot_amount
                totals["total_late_deductions"] += late_deduction
                totals["total_attendance_bonus"] += att_bonus
                totals["total_other_bonuses"] += other_bonus
                totals["total_allowances"] += allowance
                totals["total_gross"] += gross_earnings
                totals["total_advances"] += advance
                totals["total_loans"] += loan
                totals["total_other_deductions"] += other_ded
                totals["total_employee_epf"] += emp_epf
                totals["total_employee_deductions"] += tot_employee_deductions
                totals["total_net"] += net_salary
                totals["total_employer_epf"] += empr_epf
                totals["total_employer_etf"] += empr_etf
                totals["total_employer_contributions"] += (empr_epf + empr_etf)
                totals["total_contributions"] += tot_contributions

            totals_float = {k: float(v) for k, v in totals.items()}

            period_dict = dict(period)
            if not period_dict.get("period_name"):
                period_dict["period_name"] = period_dict.get("name", "Payroll Period")

            return {
                "period": period_dict,
                "rows": rows,
                "totals": totals_float,
                "employee_count": len(rows),
                "is_approved": period["status"] == "Approved"
            }
        finally:
            conn.close()

    @staticmethod
    def approve_payroll(period_id: int, approved_by: str = "Authorized Manager") -> Dict[str, Any]:
        """
        Finalizes payroll: saves snapshot into payroll_runs and payroll_details,
        updates remaining balances for loan installments, and marks period as 'Approved'.
        """
        calc_res = PayrollService.calculate_payroll_preview(period_id)
        period = calc_res["period"]
        rows = calc_res["rows"]
        totals = calc_res["totals"]

        conn = get_connection()
        try:
            with conn:
                # 1. Clean previous run & details for this period
                conn.execute("DELETE FROM payroll_details WHERE run_id IN (SELECT id FROM payroll_runs WHERE period_id = ?)", (period_id,))
                conn.execute("DELETE FROM payroll_runs WHERE period_id = ?", (period_id,))
                cur = conn.execute("""
                    INSERT INTO payroll_runs (
                        period_id, run_date, total_basic, total_ot,
                        total_late_deductions, total_bonuses, total_allowances,
                        total_advances, total_loans, total_other_deductions,
                        total_employee_epf, total_epf_employee,
                        total_gross, total_employee_deductions,
                        total_net, total_employer_epf, total_epf_employer,
                        total_employer_etf, total_etf_employer,
                        total_employer_contributions, total_statutory_contributions,
                        total_cost, status, approved_by, approved_at, snapshot_json
                    ) VALUES (?, date('now'), ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Approved', ?, CURRENT_TIMESTAMP, ?)
                """, (
                    period_id, totals["total_basic"], totals["total_ot"],
                    totals["total_late_deductions"],
                    totals["total_attendance_bonus"] + totals["total_other_bonuses"],
                    totals["total_allowances"], totals["total_advances"],
                    totals["total_loans"], totals["total_other_deductions"],
                    totals["total_employee_epf"], totals["total_employee_epf"],
                    totals["total_gross"],
                    totals["total_employee_deductions"], totals["total_net"],
                    totals["total_employer_epf"], totals["total_employer_epf"],
                    totals["total_employer_etf"], totals["total_employer_etf"],
                    totals["total_employer_contributions"], totals["total_contributions"],
                    totals["total_gross"] + totals["total_employer_contributions"],
                    approved_by, json.dumps(calc_res)
                ))
                run_id = cur.lastrowid

                # 2. Insert into payroll_details
                for r in rows:
                    conn.execute("""
                        INSERT INTO payroll_details (
                            run_id, employee_id, employee_number, employee_name,
                            basic_salary, prorated_basic, daily_rate, hourly_rate, minute_rate,
                            working_days_divisor, shift_hours, present_days,
                            absent_days, late_minutes, late_deduction, late_amount,
                            ot_hours, ot_rate, ot_amount, attendance_bonus,
                            other_bonuses, allowances, advance_deduction,
                            loan_deduction, other_deductions, gross_earnings,
                            epf_base, employee_epf_rate, employee_epf, epf_employee,
                            total_deductions, total_employee_deductions, net_salary, employer_epf_rate,
                            employer_epf, epf_employer, employer_etf_rate,
                            employer_etf, etf_employer, total_contributions
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        run_id, r["employee_id"], r["employee_number"], r["employee_name"],
                        r["basic_salary"], r["basic_salary"], r["daily_rate"], r["hourly_rate"], r["minute_rate"],
                        r["working_days_divisor"], r["shift_hours"], r["present_days"],
                        r["absent_days"], r["late_minutes"], r["late_deduction"], r["late_deduction"],
                        r["ot_hours"], r["ot_rate"], r["ot_amount"], r["attendance_bonus"],
                        r["other_bonuses"], r["allowances"], r["advance_deduction"],
                        r["loan_deduction"], r["other_deductions"], r["gross_earnings"],
                        r["epf_base"], r["employee_epf_rate"], r["employee_epf"], r["employee_epf"],
                        r["total_deductions"], r["total_deductions"], r["net_salary"], r["employer_epf_rate"],
                        r["employer_epf"], r["employer_epf"], r["employer_etf_rate"],
                        r["employer_etf"], r["employer_etf"], r["total_contributions"]
                    ))

                # 3. Update remaining loan balances for active deductions in this period
                conn.execute("""
                    UPDATE employee_deductions
                    SET remaining_balance = max(0.0, remaining_balance - amount)
                    WHERE period_id = ? AND category = 'Loan Installments' AND remaining_balance > 0
                """, (period_id,))

                # 4. Mark Period as Approved
                conn.execute("""
                    UPDATE payroll_periods
                    SET status = 'Approved', approved_by = ?, approved_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (approved_by, period_id))

                # Audit log
                audit_cols = [col[1] for col in conn.execute("PRAGMA table_info(audit_logs)").fetchall()]
                if "record_type" in audit_cols:
                    conn.execute("""
                        INSERT INTO audit_logs (action, record_type, entity_name, record_id, entity_id, reason, details, user_name)
                        VALUES ('APPROVE_PAYROLL', 'payroll_runs', 'payroll_runs', ?, ?, ?, ?, ?)
                    """, (str(run_id), str(run_id), f"Payroll period '{period['period_name']}' finalized with net {totals['total_net']}", f"Payroll period '{period['period_name']}' finalized with net {totals['total_net']}", approved_by))
                else:
                    conn.execute("""
                        INSERT INTO audit_logs (action, entity_name, entity_id, details, user_name)
                        VALUES ('APPROVE_PAYROLL', 'payroll_runs', ?, ?, ?)
                    """, (str(run_id), f"Payroll period '{period['period_name']}' finalized with net {totals['total_net']}", approved_by))

            return {"success": True, "run_id": run_id, "message": "Payroll approved and finalized successfully."}
        finally:
            conn.close()

    @staticmethod
    def get_approved_payroll(period_id: int) -> Optional[Dict[str, Any]]:
        conn = get_connection()
        try:
            run = conn.execute("SELECT * FROM payroll_runs WHERE period_id = ?", (period_id,)).fetchone()
            if not run:
                return None
            period = conn.execute("SELECT * FROM payroll_periods WHERE id = ?", (period_id,)).fetchone()
            details = conn.execute("SELECT * FROM payroll_details WHERE run_id = ? ORDER BY employee_number ASC", (run["id"],)).fetchall()
            return {
                "run": dict(run),
                "period": dict(period) if period else {},
                "rows": [dict(d) for d in details]
            }
        finally:
            conn.close()
