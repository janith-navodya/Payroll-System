"""
Excel Payroll Report Generator.
Generates an 11-sheet workbook using OpenPyXL with professional styling,
freeze panes, currency formatting, borders, summary formulas, and signature blocks.
"""

from pathlib import Path
from datetime import date
from typing import Optional
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from ..core.config import REPORTS_DIR, COMPANY_DEFAULT_NAME
from ..database.connection import DatabaseManager
from ..engines.statutory_engine import StatutoryEngine


class ExcelReportService:
    # Styling Palette
    PRIMARY_COLOR = "1B365D"    # Deep Navy
    SECONDARY_COLOR = "2E75B6"  # Slate Blue
    ACCENT_COLOR = "D9E1F2"     # Light Blue Tint
    HEADER_FILL = PatternFill(start_color="1B365D", end_color="1B365D", fill_type="solid")
    SUBHEADER_FILL = PatternFill(start_color="2E75B6", end_color="2E75B6", fill_type="solid")
    ZEBRA_FILL = PatternFill(start_color="F2F5F9", end_color="F2F5F9", fill_type="solid")
    TOTAL_FILL = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")

    HEADER_FONT = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    SUBHEADER_FONT = Font(name="Segoe UI", size=10, bold=True, color="FFFFFF")
    TITLE_FONT = Font(name="Segoe UI", size=16, bold=True, color="1B365D")
    SUBTITLE_FONT = Font(name="Segoe UI", size=11, bold=True, color="595959")
    REGULAR_FONT = Font(name="Segoe UI", size=10)
    BOLD_FONT = Font(name="Segoe UI", size=10, bold=True)
    TOTAL_FONT = Font(name="Segoe UI", size=10, bold=True, color="1B365D")

    THIN_BORDER = Border(
        left=Side(style="thin", color="D3D3D3"),
        right=Side(style="thin", color="D3D3D3"),
        top=Side(style="thin", color="D3D3D3"),
        bottom=Side(style="thin", color="D3D3D3")
    )
    DOUBLE_BOTTOM_BORDER = Border(
        left=Side(style="thin", color="D3D3D3"),
        right=Side(style="thin", color="D3D3D3"),
        top=Side(style="thin", color="000000"),
        bottom=Side(style="double", color="000000")
    )

    CURRENCY_FORMAT = 'Rs. #,##0.00'
    NUMBER_FORMAT = '#,##0'

    @classmethod
    def generate_full_payroll_workbook(cls, run_id: int) -> Path:
        """Generates the full 11-sheet payroll Excel workbook."""
        wb = openpyxl.Workbook()
        # Remove default sheet
        wb.remove(wb.active)

        # Fetch Run & Company Info
        run = DatabaseManager.execute_query("SELECT * FROM payroll_runs WHERE id = ?", (run_id,))[0]
        period = DatabaseManager.execute_query("SELECT * FROM payroll_periods WHERE id = ?", (run["period_id"],))[0]
        companies = DatabaseManager.execute_query("SELECT * FROM companies LIMIT 1")
        company_name = companies[0]["name"] if companies else COMPANY_DEFAULT_NAME

        details = DatabaseManager.execute_query(
            """
            SELECT d.*, e.employee_number, e.full_name, e.nic_number, e.epf_member_number,
                   e.etf_member_number, e.bank_name, e.bank_account_number, dep.name as department_name
            FROM payroll_details d
            JOIN employees e ON d.employee_id = e.id
            LEFT JOIN departments dep ON e.department_id = dep.id
            WHERE d.run_id = ?
            ORDER BY e.employee_number ASC
            """,
            (run_id,)
        )

        period_label = f"{period['name']} ({period['start_date']} to {period['end_date']})"

        # Generate each of the 11 sheets
        cls._create_sheet1_final_salary(wb, company_name, period_label, details)
        cls._create_sheet2_attendance_details(wb, company_name, period_label, period)
        cls._create_sheet3_attendance_summary(wb, company_name, period_label, details)
        cls._create_sheet4_deductions(wb, company_name, period_label, details)
        cls._create_sheet5_bonuses_allowances(wb, company_name, period_label, details)
        cls._create_sheet6_loans_advances(wb, company_name, period_label, details)
        cls._create_sheet7_epf_summary(wb, company_name, period_label, details)
        cls._create_sheet8_etf_summary(wb, company_name, period_label, details)
        cls._create_sheet9_apit_summary(wb, company_name, period_label, details)
        cls._create_sheet10_employer_cost(wb, company_name, period_label, details)
        cls._create_sheet11_statutory_calendar(wb, company_name, period, details)

        # Save workbook
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        filename = f"Payroll_{period['start_date']}_to_{period['end_date']}.xlsx"
        filepath = REPORTS_DIR / filename
        wb.save(filepath)
        return filepath

    @classmethod
    def _apply_header(cls, ws, company_name: str, sheet_title: str, period_label: str, max_col: int):
        """Header banner with company branding and freeze panes."""
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max_col)
        ws.cell(row=1, column=1, value=company_name.upper()).font = cls.TITLE_FONT
        ws.cell(row=1, column=1).alignment = Alignment(horizontal="center", vertical="center")

        ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max_col)
        ws.cell(row=2, column=1, value=f"{sheet_title} – {period_label}").font = cls.SUBTITLE_FONT
        ws.cell(row=2, column=1).alignment = Alignment(horizontal="center", vertical="center")

        ws.row_dimensions[1].height = 28
        ws.row_dimensions[2].height = 20
        ws.row_dimensions[4].height = 26

    @classmethod
    def _create_sheet1_final_salary(cls, wb, company_name: str, period_label: str, details):
        ws = wb.create_sheet(title="Final Salary Sheet")
        cols = [
            "No.", "Employee ID", "Employee Name", "NIC", "EPF Number", "Basic Salary",
            "Other Earnings", "Total Present Days", "Late Minutes", "Late Amount",
            "OT Minutes", "OT Hours", "OT Rate", "OT Amount", "Attendance Bonus",
            "Other Bonuses", "Allowances", "Advance Deduction", "Loan Deduction",
            "Other Deductions", "EPF Employee 8%", "APIT", "Total Employee Deductions",
            "Gross Earnings", "Net Salary", "EPF Employer 12%", "ETF Employer 3%", "Total Employer Contributions"
        ]
        cls._apply_header(ws, company_name, "FINAL SALARY SHEET", period_label, len(cols))

        # Header Row
        for col_idx, col_name in enumerate(cols, 1):
            cell = ws.cell(row=4, column=col_idx, value=col_name)
            cell.fill = cls.HEADER_FILL
            cell.font = cls.HEADER_FONT
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

        row_idx = 5
        for i, d in enumerate(details, 1):
            fill = cls.ZEBRA_FILL if i % 2 == 0 else PatternFill(fill_type=None)
            row_data = [
                i, d["employee_number"], d["full_name"], d["nic_number"], d["epf_member_number"] or "-",
                d["basic_salary"], d["other_bonuses"] + d["allowances"], d["present_days"],
                d["late_minutes"], d["late_amount"], d["normal_ot_minutes"] + d["holiday_ot_minutes"],
                d["ot_hours"], d["ot_rate"], d["ot_amount"], d["attendance_bonus"],
                d["other_bonuses"], d["allowances"], d["advance_deduction"], d["loan_deduction"],
                d["other_deductions"] + d["no_pay_deduction"], d["epf_employee"], d["apit_tax"],
                d["total_employee_deductions"], d["gross_earnings"], d["net_salary"],
                d["epf_employer"], d["etf_employer"], d["total_employer_contributions"]
            ]
            for col_idx, val in enumerate(row_data, 1):
                cell = ws.cell(row=row_idx, column=col_idx, value=val)
                cell.font = cls.REGULAR_FONT
                cell.border = cls.THIN_BORDER
                if fill.fill_type:
                    cell.fill = fill
                # Formatting
                if col_idx in [6, 7, 10, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28]:
                    cell.number_format = cls.CURRENCY_FORMAT
                    cell.alignment = Alignment(horizontal="right")
                elif col_idx in [1, 8, 9, 11]:
                    cell.number_format = cls.NUMBER_FORMAT
                    cell.alignment = Alignment(horizontal="center")
                elif col_idx == 12:
                    cell.number_format = '0.00'
                    cell.alignment = Alignment(horizontal="right")
                else:
                    cell.alignment = Alignment(horizontal="left")
            row_idx += 1

        # Summary Row
        ws.cell(row=row_idx, column=3, value="TOTAL").font = cls.TOTAL_FONT
        for col_idx in [6, 7, 10, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28]:
            col_letter = get_column_letter(col_idx)
            cell = ws.cell(row=row_idx, column=col_idx, value=f"=SUM({col_letter}5:{col_letter}{row_idx-1})")
            cell.font = cls.TOTAL_FONT
            cell.fill = cls.TOTAL_FILL
            cell.border = cls.DOUBLE_BOTTOM_BORDER
            cell.number_format = cls.CURRENCY_FORMAT
            cell.alignment = Alignment(horizontal="right")

        # Freeze Panes and Auto-width
        ws.freeze_panes = "F5"
        cls._adjust_column_widths(ws)

        # Signatures Area
        sig_row = row_idx + 4
        ws.cell(row=sig_row, column=3, value="Prepared By: ___________________").font = cls.BOLD_FONT
        ws.cell(row=sig_row, column=12, value="Checked By: ___________________").font = cls.BOLD_FONT
        ws.cell(row=sig_row, column=22, value="Approved By: ___________________").font = cls.BOLD_FONT

    @classmethod
    def _create_sheet2_attendance_details(cls, wb, company_name: str, period_label: str, period):
        ws = wb.create_sheet(title="Attendance Details")
        cols = ["No.", "Date", "Emp No", "Employee Name", "Department", "Shift", "In Time", "Out Time", "Hours", "Late (Min)", "OT (Min)", "Status"]
        cls._apply_header(ws, company_name, "DAILY ATTENDANCE DETAILS", period_label, len(cols))

        for c_idx, col in enumerate(cols, 1):
            cell = ws.cell(row=4, column=c_idx, value=col)
            cell.fill = cls.HEADER_FILL
            cell.font = cls.HEADER_FONT
            cell.alignment = Alignment(horizontal="center")

        rows = DatabaseManager.execute_query(
            """
            SELECT a.*, e.employee_number, e.full_name, dep.name as department_name, s.name as shift_name
            FROM attendance a
            JOIN employees e ON a.employee_id = e.id
            LEFT JOIN departments dep ON e.department_id = dep.id
            LEFT JOIN shifts s ON a.shift_id = s.id
            WHERE a.attendance_date BETWEEN ? AND ?
            ORDER BY a.attendance_date ASC, e.employee_number ASC
            """,
            (period["start_date"], period["end_date"])
        )

        r_idx = 5
        for i, r in enumerate(rows, 1):
            ws.append([
                i, r["attendance_date"], r["employee_number"], r["full_name"], r["department_name"] or "-",
                r["shift_name"] or "Day Shift", r["actual_in"] or "-", r["actual_out"] or "-",
                r["working_hours"], r["late_minutes"], r["ot_minutes"], r["attendance_status"]
            ])
            r_idx += 1

        ws.freeze_panes = "A5"
        cls._adjust_column_widths(ws)

    @classmethod
    def _create_sheet3_attendance_summary(cls, wb, company_name: str, period_label: str, details):
        ws = wb.create_sheet(title="Attendance Summary")
        cols = ["No.", "Emp No", "Employee Name", "Department", "Present Days", "Absent Days", "Leave Days", "Late Minutes", "OT Minutes", "OT Hours"]
        cls._apply_header(ws, company_name, "ATTENDANCE PERIOD SUMMARY", period_label, len(cols))

        for c_idx, col in enumerate(cols, 1):
            cell = ws.cell(row=4, column=c_idx, value=col)
            cell.fill = cls.HEADER_FILL
            cell.font = cls.HEADER_FONT
            cell.alignment = Alignment(horizontal="center")

        for i, d in enumerate(details, 1):
            ws.append([
                i, d["employee_number"], d["full_name"], d["department_name"] or "-",
                d["present_days"], d["absent_days"], d["leave_days"], d["late_minutes"],
                d["normal_ot_minutes"] + d["holiday_ot_minutes"], d["ot_hours"]
            ])
        ws.freeze_panes = "A5"
        cls._adjust_column_widths(ws)

    @classmethod
    def _create_sheet4_deductions(cls, wb, company_name: str, period_label: str, details):
        ws = wb.create_sheet(title="Deductions")
        cols = ["No.", "Emp No", "Employee Name", "Late Deduction", "Advance Repayment", "Loan Instalment", "No Pay Deduction", "Other Deductions", "EPF Employee 8%", "APIT Tax", "Total Deductions"]
        cls._apply_header(ws, company_name, "DEDUCTIONS BREAKDOWN", period_label, len(cols))
        for c_idx, col in enumerate(cols, 1):
            cell = ws.cell(row=4, column=c_idx, value=col)
            cell.fill = cls.HEADER_FILL
            cell.font = cls.HEADER_FONT
            cell.alignment = Alignment(horizontal="center")
        for i, d in enumerate(details, 1):
            ws.append([
                i, d["employee_number"], d["full_name"], d["late_amount"], d["advance_deduction"],
                d["loan_deduction"], d["no_pay_deduction"], d["other_deductions"], d["epf_employee"],
                d["apit_tax"], d["total_employee_deductions"]
            ])
        ws.freeze_panes = "A5"
        cls._adjust_column_widths(ws)

    @classmethod
    def _create_sheet5_bonuses_allowances(cls, wb, company_name: str, period_label: str, details):
        ws = wb.create_sheet(title="Bonuses & Allowances")
        cols = ["No.", "Emp No", "Employee Name", "Basic Salary", "Attendance Bonus", "Performance / Other Bonus", "Allowances", "Overtime Amount", "Total Additional Earnings"]
        cls._apply_header(ws, company_name, "BONUSES AND ALLOWANCES SUMMARY", period_label, len(cols))
        for c_idx, col in enumerate(cols, 1):
            cell = ws.cell(row=4, column=c_idx, value=col)
            cell.fill = cls.HEADER_FILL
            cell.font = cls.HEADER_FONT
            cell.alignment = Alignment(horizontal="center")
        for i, d in enumerate(details, 1):
            add_total = d["attendance_bonus"] + d["other_bonuses"] + d["allowances"] + d["ot_amount"]
            ws.append([i, d["employee_number"], d["full_name"], d["basic_salary"], d["attendance_bonus"], d["other_bonuses"], d["allowances"], d["ot_amount"], add_total])
        ws.freeze_panes = "A5"
        cls._adjust_column_widths(ws)

    @classmethod
    def _create_sheet6_loans_advances(cls, wb, company_name: str, period_label: str, details):
        ws = wb.create_sheet(title="Loans & Advances")
        cols = ["No.", "Emp No", "Employee Name", "Loan Type", "Original Amount", "Instalment", "Period Deduction", "Remaining Balance", "Status"]
        cls._apply_header(ws, company_name, "EMPLOYEE LOANS & ADVANCES SCHEDULE", period_label, len(cols))
        for c_idx, col in enumerate(cols, 1):
            cell = ws.cell(row=4, column=c_idx, value=col)
            cell.fill = cls.HEADER_FILL
            cell.font = cls.HEADER_FONT
            cell.alignment = Alignment(horizontal="center")
        loans = DatabaseManager.execute_query(
            """
            SELECT l.*, e.employee_number, e.full_name
            FROM employee_loans l
            JOIN employees e ON l.employee_id = e.id
            ORDER BY e.employee_number ASC
            """
        )
        for i, l in enumerate(loans, 1):
            ws.append([i, l["employee_number"], l["full_name"], l["loan_type"], l["original_amount"], l["monthly_instalment"], l["monthly_instalment"], l["outstanding_balance"], l["status"]])
        ws.freeze_panes = "A5"
        cls._adjust_column_widths(ws)

    @classmethod
    def _create_sheet7_epf_summary(cls, wb, company_name: str, period_label: str, details):
        ws = wb.create_sheet(title="EPF Summary")
        cols = ["No.", "EPF Member No", "NIC", "Employee Name", "EPF Applicable Base", "Employee EPF 8%", "Employer EPF 12%", "Total EPF Contribution (20%)"]
        cls._apply_header(ws, company_name, "EMPLOYEES' PROVIDENT FUND (EPF) MONTHLY RETURN", period_label, len(cols))
        for c_idx, col in enumerate(cols, 1):
            cell = ws.cell(row=4, column=c_idx, value=col)
            cell.fill = cls.HEADER_FILL
            cell.font = cls.HEADER_FONT
            cell.alignment = Alignment(horizontal="center")
        for i, d in enumerate(details, 1):
            tot_epf = d["epf_employee"] + d["epf_employer"]
            ws.append([i, d["epf_member_number"] or "-", d["nic_number"], d["full_name"], d["epf_base"], d["epf_employee"], d["epf_employer"], tot_epf])
        ws.freeze_panes = "A5"
        cls._adjust_column_widths(ws)

    @classmethod
    def _create_sheet8_etf_summary(cls, wb, company_name: str, period_label: str, details):
        ws = wb.create_sheet(title="ETF Summary")
        cols = ["No.", "ETF Member / EPF No", "NIC", "Employee Name", "ETF Applicable Base", "Employer ETF 3%", "Employee Deduction (0%)", "Total ETF Contribution"]
        cls._apply_header(ws, company_name, "EMPLOYEES' TRUST FUND (ETF) MONTHLY REMITTANCE SCHEDULE", period_label, len(cols))
        for c_idx, col in enumerate(cols, 1):
            cell = ws.cell(row=4, column=c_idx, value=col)
            cell.fill = cls.HEADER_FILL
            cell.font = cls.HEADER_FONT
            cell.alignment = Alignment(horizontal="center")
        for i, d in enumerate(details, 1):
            ws.append([i, d["etf_member_number"] or d["epf_member_number"] or "-", d["nic_number"], d["full_name"], d["etf_base"], d["etf_employer"], 0.00, d["etf_employer"]])
        ws.freeze_panes = "A5"
        cls._adjust_column_widths(ws)

    @classmethod
    def _create_sheet9_apit_summary(cls, wb, company_name: str, period_label: str, details):
        ws = wb.create_sheet(title="APIT Summary")
        cols = ["No.", "Emp No", "Employee Name", "NIC", "Tax Status", "Gross Taxable Earnings", "Monthly Tax Free Relief", "APIT Tax Deducted"]
        cls._apply_header(ws, company_name, "ADVANCE PERSONAL INCOME TAX (APIT) SUMMARY", period_label, len(cols))
        for c_idx, col in enumerate(cols, 1):
            cell = ws.cell(row=4, column=c_idx, value=col)
            cell.fill = cls.HEADER_FILL
            cell.font = cls.HEADER_FONT
            cell.alignment = Alignment(horizontal="center")
        for i, d in enumerate(details, 1):
            ws.append([i, d["employee_number"], d["full_name"], d["nic_number"], "Primary", d["gross_earnings"], 100000.00, d["apit_tax"]])
        ws.freeze_panes = "A5"
        cls._adjust_column_widths(ws)

    @classmethod
    def _create_sheet10_employer_cost(cls, wb, company_name: str, period_label: str, details):
        ws = wb.create_sheet(title="Employer Cost Summary")
        cols = ["No.", "Emp No", "Employee Name", "Gross Earnings", "EPF Employer 12%", "ETF Employer 3%", "Total Statutory Cost", "Total Company Employment Cost"]
        cls._apply_header(ws, company_name, "TOTAL EMPLOYER PAYROLL COST ANALYSIS", period_label, len(cols))
        for c_idx, col in enumerate(cols, 1):
            cell = ws.cell(row=4, column=c_idx, value=col)
            cell.fill = cls.HEADER_FILL
            cell.font = cls.HEADER_FONT
            cell.alignment = Alignment(horizontal="center")
        for i, d in enumerate(details, 1):
            ws.append([i, d["employee_number"], d["full_name"], d["gross_earnings"], d["epf_employer"], d["etf_employer"], d["total_employer_contributions"], d["total_employer_cost"]])
        ws.freeze_panes = "A5"
        cls._adjust_column_widths(ws)

    @classmethod
    def _create_sheet11_statutory_calendar(cls, wb, company_name: str, period, details):
        ws = wb.create_sheet(title="Statutory Monthly Summary")
        cols = ["Contribution Month", "Month Name", "Days in Month", "Allocated Earnings", "Employee EPF 8%", "Employer EPF 12%", "Employer ETF 3%", "Total Remittance"]
        cls._apply_header(ws, company_name, "STATUTORY CALENDAR-MONTH CONTRIBUTION ALLOCATION", f"Splits: {period['start_date']} to {period['end_date']}", len(cols))
        for c_idx, col in enumerate(cols, 1):
            cell = ws.cell(row=4, column=c_idx, value=col)
            cell.fill = cls.HEADER_FILL
            cell.font = cls.HEADER_FONT
            cell.alignment = Alignment(horizontal="center")

        total_earnings = sum(d["epf_base"] for d in details)
        from datetime import datetime
        d_start = datetime.strptime(period["start_date"], "%Y-%m-%d").date()
        d_end = datetime.strptime(period["end_date"], "%Y-%m-%d").date()
        splits = StatutoryEngine.split_earnings_by_calendar_month(d_start, d_end, total_earnings)

        for s in splits:
            tot_remit = s["epf_employee"] + s["epf_employer"] + s["etf_employer"]
            ws.append([s["contribution_month"], s["month_name"], s["days"], float(s["allocated_earnings"]), float(s["epf_employee"]), float(s["epf_employer"]), float(s["etf_employer"]), float(tot_remit)])
        ws.freeze_panes = "A5"
        cls._adjust_column_widths(ws)

    @classmethod
    def _adjust_column_widths(cls, ws):
        """Auto-adjust column widths for readability."""
        for col in ws.columns:
            max_len = 0
            col_letter = get_column_letter(col[0].column)
            for cell in col:
                val = str(cell.value or "")
                if cell.row > 2 and len(val) > max_len:
                    max_len = len(val)
            ws.column_dimensions[col_letter].width = max(max_len + 3, 11)

    @classmethod
    def export_monthly_salary_sheet(cls, period_id: Optional[int] = None, target_path: Optional[str] = None) -> Path:
        """Export single-sheet or clean final monthly salary sheet to given target path."""
        if not period_id:
            p_rows = DatabaseManager.execute_query("SELECT id FROM payroll_periods ORDER BY id DESC LIMIT 1")
            if not p_rows:
                raise ValueError("No payroll periods available to export.")
            period_id = p_rows[0]["id"]
        else:
            p_check = DatabaseManager.execute_query("SELECT id FROM payroll_periods WHERE id = ?", (period_id,))
            if not p_check:
                p_rows = DatabaseManager.execute_query("SELECT id FROM payroll_periods ORDER BY id DESC LIMIT 1")
                if p_rows:
                    period_id = p_rows[0]["id"]

        # Find run_id for period_id, or create if needed
        runs = DatabaseManager.execute_query("SELECT id FROM payroll_runs WHERE period_id = ? ORDER BY id DESC LIMIT 1", (period_id,))
        if runs:
            run_id = runs[0]["id"]
            wb_path = cls.generate_full_payroll_workbook(run_id)
            if target_path and str(wb_path) != str(target_path):
                import shutil
                shutil.copyfile(wb_path, target_path)
                return Path(target_path)
            return wb_path
        else:
            # Generate workbook from period_id directly
            from .payroll_service import PayrollService
            PayrollService.process_payroll(period_id)
            runs = DatabaseManager.execute_query("SELECT id FROM payroll_runs WHERE period_id = ? ORDER BY id DESC LIMIT 1", (period_id,))
            run_id = runs[0]["id"]
            wb_path = cls.generate_full_payroll_workbook(run_id)
            if target_path and str(wb_path) != str(target_path):
                import shutil
                shutil.copyfile(wb_path, target_path)
                return Path(target_path)
            return wb_path

