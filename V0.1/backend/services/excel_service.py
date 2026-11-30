import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from typing import Dict, Any, Optional
from datetime import datetime
from pathlib import Path
from ..database.connection import get_connection
from .payroll_service import PayrollService

class ExcelService:
    @staticmethod
    def export_payroll_workbook(period_id: int, target_filepath: str) -> str:
        """
        Exports final payroll sheet matching user requirements into a professional Excel workbook.
        """
        # Always calculate real-time live payroll data so exported Excel matches the screen and latest database records 100%
        calc_data = PayrollService.calculate_payroll_preview(period_id)
        period = calc_data["period"]
        rows = calc_data["rows"]

        # Keep approved snapshot in sync if period was marked Approved
        if period.get("status") == "Approved":
            try:
                PayrollService.approve_payroll(period_id, approved_by="Realtime Auto-Sync")
            except Exception:
                pass

        conn = get_connection()
        comp = conn.execute("SELECT * FROM companies LIMIT 1").fetchone()
        company_name = comp["name"] if comp else "Payroll Management System"
        conn.close()

        wb = openpyxl.Workbook()
        
        # Sheet 1: Payroll Sheet
        ws = wb.active
        ws.title = "Payroll Sheet"
        ws.views.sheetView[0].showGridLines = True

        # Styles
        navy_header_fill = PatternFill(start_color="172554", end_color="172554", fill_type="solid")
        title_font = Font(name="Calibri", size=16, bold=True, color="FFFFFF")
        sub_font = Font(name="Calibri", size=11, bold=True, color="1E293B")
        header_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        data_font = Font(name="Calibri", size=10, color="1E293B")
        total_font = Font(name="Calibri", size=10, bold=True, color="1E293B")

        blue_column_header = PatternFill(start_color="2563EB", end_color="2563EB", fill_type="solid")
        slate_header = PatternFill(start_color="334155", end_color="334155", fill_type="solid")
        total_fill = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")

        thin_border_side = Side(border_style="thin", color="CBD5E1")
        cell_border = Border(left=thin_border_side, right=thin_border_side, top=thin_border_side, bottom=thin_border_side)
        double_bottom_side = Side(border_style="double", color="1E293B")
        total_border = Border(left=thin_border_side, right=thin_border_side, top=thin_border_side, bottom=double_bottom_side)

        currency_format = '#,##0.00'
        hours_format = '#,##0.00'
        int_format = '#,##0'

        # Row 1-3: Company Banner
        ws.merge_cells("A1:T1")
        top_cell = ws["A1"]
        top_cell.value = f"{company_name.upper()} - PAYROLL STATEMENT"
        top_cell.font = title_font
        top_cell.fill = navy_header_fill
        top_cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[1].height = 36

        # Row 2: Period Details
        ws.merge_cells("A2:T2")
        p_cell = ws["A2"]
        p_cell.value = f"Payroll Period: {period.get('period_name')}  |  Dates: {period.get('start_date')} to {period.get('end_date')}  |  Working Days Divisor: {period.get('working_days_divisor', 25)}  |  Exported: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        p_cell.font = sub_font
        p_cell.alignment = Alignment(horizontal="center", vertical="center")
        p_cell.fill = PatternFill(start_color="E2E8F0", end_color="E2E8F0", fill_type="solid")
        ws.row_dimensions[2].height = 22

        ws.row_dimensions[3].height = 10

        # Row 4: Column Headers
        headers = [
            ("Employee ID", Alignment(horizontal="center")),
            ("Employee Name", Alignment(horizontal="left")),
            ("Basic Salary", Alignment(horizontal="right")),
            ("OT Hours", Alignment(horizontal="right")),
            ("OT Amount", Alignment(horizontal="right")),
            ("Late Minutes", Alignment(horizontal="right")),
            ("Late Deduction", Alignment(horizontal="right")),
            ("Attendance Bonus", Alignment(horizontal="right")),
            ("Other Bonuses", Alignment(horizontal="right")),
            ("Allowances", Alignment(horizontal="right")),
            ("Gross Earnings", Alignment(horizontal="right")),
            ("Advance", Alignment(horizontal="right")),
            ("Loan", Alignment(horizontal="right")),
            ("Other Deductions", Alignment(horizontal="right")),
            ("Employee EPF", Alignment(horizontal="right")),
            ("Total Deductions", Alignment(horizontal="right")),
            ("Net Salary", Alignment(horizontal="right")),
            ("Employer EPF", Alignment(horizontal="right")),
            ("Employer ETF", Alignment(horizontal="right")),
            ("Total Contribution", Alignment(horizontal="right"))
        ]

        ws.row_dimensions[4].height = 28
        for col_idx, (h_name, align) in enumerate(headers, start=1):
            c = ws.cell(row=4, column=col_idx, value=h_name)
            c.font = header_font
            c.fill = blue_column_header if col_idx in (3, 11, 16, 17) else slate_header
            c.alignment = Alignment(horizontal=align.horizontal, vertical="center", wrap_text=True)
            c.border = cell_border

        # Data Rows
        start_row = 5
        curr_row = start_row
        for r in rows:
            ws.row_dimensions[curr_row].height = 20
            row_vals = [
                (r["employee_number"], "@", "center"),
                (r["employee_name"], "@", "left"),
                (r["basic_salary"], currency_format, "right"),
                (r["ot_hours"], hours_format, "right"),
                (r["ot_amount"], currency_format, "right"),
                (r["late_minutes"], int_format, "right"),
                (r["late_deduction"], currency_format, "right"),
                (r["attendance_bonus"], currency_format, "right"),
                (r["other_bonuses"], currency_format, "right"),
                (r["allowances"], currency_format, "right"),
                (r["gross_earnings"], currency_format, "right"),
                (r["advance_deduction"], currency_format, "right"),
                (r["loan_deduction"], currency_format, "right"),
                (r["other_deductions"], currency_format, "right"),
                (r["employee_epf"], currency_format, "right"),
                (r["total_deductions"], currency_format, "right"),
                (r["net_salary"], currency_format, "right"),
                (r["employer_epf"], currency_format, "right"),
                (r["employer_etf"], currency_format, "right"),
                (r["total_contributions"], currency_format, "right"),
            ]
            for col_idx, (val, fmt, h_align) in enumerate(row_vals, start=1):
                c = ws.cell(row=curr_row, column=col_idx, value=val)
                c.font = data_font
                c.alignment = Alignment(horizontal=h_align, vertical="center")
                c.border = cell_border
                c.number_format = fmt
                if col_idx in (11, 16, 17):  # Gross, Total Ded, Net
                    c.font = Font(name="Calibri", size=10, bold=True, color="1E293B")
                    c.fill = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
            curr_row += 1

        # Totals Row
        end_data_row = curr_row - 1
        ws.row_dimensions[curr_row].height = 24
        lbl_cell = ws.cell(row=curr_row, column=1, value="TOTAL")
        lbl_cell.font = total_font
        lbl_cell.fill = total_fill
        lbl_cell.alignment = Alignment(horizontal="center", vertical="center")
        lbl_cell.border = total_border

        ws.cell(row=curr_row, column=2, value="").border = total_border
        ws.cell(row=curr_row, column=2).fill = total_fill

        # Sum formulas for numeric columns
        for col_idx in range(3, 21):
            col_letter = get_column_letter(col_idx)
            c = ws.cell(row=curr_row, column=col_idx)
            if end_data_row >= start_row:
                c.value = f"=SUM({col_letter}{start_row}:{col_letter}{end_data_row})"
            else:
                c.value = 0.00
            c.font = total_font
            c.fill = total_fill
            c.border = total_border
            c.alignment = Alignment(horizontal="right", vertical="center")
            c.number_format = hours_format if col_idx in (4, 6) else currency_format

        # Auto-fit column widths
        for col in ws.columns:
            max_len = 0
            col_idx = col[0].column
            col_letter = get_column_letter(col_idx)
            for cell in col:
                if cell.row in (1, 2):
                    continue
                val_str = str(cell.value or "")
                max_len = max(max_len, len(val_str))
            ws.column_dimensions[col_letter].width = max(max_len + 4, 12)

        # Freeze Header Row at row 4
        ws.freeze_panes = "A5"

        # Auto filter
        ws.auto_filter.ref = f"A4:T{end_data_row}"

        # Sheet 2: Attendance Details
        ws2 = wb.create_sheet(title="Attendance Breakdown")
        ws2.views.sheetView[0].showGridLines = True
        ws2.append(["Employee ID", "Employee Name", "Date", "In Time", "Out Time", "Working Hours", "Late Minutes", "OT Hours", "Status"])
        for c in ws2[1]:
            c.font = header_font
            c.fill = navy_header_fill
            c.alignment = Alignment(horizontal="center", vertical="center")

        conn = get_connection()
        att_rows = conn.execute("""
            SELECT e.employee_number, e.full_name, a.attendance_date, a.in_time, a.out_time,
                   a.working_hours, a.late_minutes, a.ot_hours, a.attendance_status
            FROM attendance a
            JOIN employees e ON a.employee_id = e.id
            WHERE a.attendance_date BETWEEN ? AND ?
            ORDER BY a.attendance_date ASC, e.employee_number ASC
        """, (period["start_date"], period["end_date"])).fetchall()
        conn.close()

        for a in att_rows:
            ws2.append([
                a["employee_number"], a["full_name"], a["attendance_date"],
                a["in_time"] or "-", a["out_time"] or "-",
                float(a["working_hours"] or 0.0), int(a["late_minutes"] or 0),
                float(a["ot_hours"] or 0.0), a["attendance_status"] or "Present"
            ])

        for col in ws2.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            ws2.column_dimensions[get_column_letter(col[0].column)].width = max(max_len + 3, 12)

        out_path = Path(target_filepath)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        wb.save(str(out_path))
        return str(out_path)

    @staticmethod
    def export_report_workbook(report_type: str, period_id: Optional[int], target_filepath: str) -> str:
        """
        Exports the selected specific report into an executive Excel workbook.
        Supports: payroll_summary, epf_etf_summary, attendance_summary, late_report, ot_report, deductions_report, bonuses_report
        """
        if report_type == "payroll_summary" and period_id:
            return ExcelService.export_payroll_workbook(period_id, target_filepath)

        from .report_service import ReportService
        report_data = ReportService.get_report_data(report_type, period_id)

        conn = get_connection()
        comp = conn.execute("SELECT * FROM companies LIMIT 1").fetchone()
        company_name = comp["name"] if comp else "Ceylon Business Solutions (Pvt) Ltd"
        conn.close()

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Report"
        ws.views.sheetView[0].showGridLines = True

        title_text = report_data.get("title", "Payroll System Report")
        rows = report_data.get("rows", [])

        # Styles
        navy_header_fill = PatternFill(start_color="172554", end_color="172554", fill_type="solid")
        blue_column_header = PatternFill(start_color="2563EB", end_color="2563EB", fill_type="solid")
        title_font = Font(name="Calibri", size=15, bold=True, color="FFFFFF")
        sub_font = Font(name="Calibri", size=10, bold=True, color="1E293B")
        header_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        data_font = Font(name="Calibri", size=10, color="1E293B")
        total_font = Font(name="Calibri", size=10, bold=True, color="1E293B")
        total_fill = PatternFill(start_color="F1F5F9", end_color="F1F5F9", fill_type="solid")

        thin_border_side = Side(border_style="thin", color="CBD5E1")
        cell_border = Border(left=thin_border_side, right=thin_border_side, top=thin_border_side, bottom=thin_border_side)
        double_bottom_side = Side(border_style="double", color="1E293B")
        total_border = Border(left=thin_border_side, right=thin_border_side, top=thin_border_side, bottom=double_bottom_side)

        hidden_keys = {"id", "employee_id", "period_id", "created_at", "updated_at"}

        col_keys = []
        if rows:
            for k in rows[0].keys():
                if k not in hidden_keys:
                    col_keys.append(k)
        else:
            col_keys = ["No Records Found"]

        col_count = max(len(col_keys), 6)
        end_col_letter = get_column_letter(col_count)

        # Title Block Row 1: Company Header
        ws.merge_cells(f"A1:{end_col_letter}1")
        c1 = ws["A1"]
        c1.value = company_name.upper()
        c1.font = title_font
        c1.fill = navy_header_fill
        c1.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[1].height = 36

        # Subtitle Row 2: Report Title and Export Timestamp
        ws.merge_cells(f"A2:{end_col_letter}2")
        c2 = ws["A2"]
        c2.value = f"{title_text.upper()}  |  Exported: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        c2.font = sub_font
        c2.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[2].height = 24

        # Table Header Row 4
        ws.row_dimensions[4].height = 28
        headers_display = [k.replace("_", " ").title() for k in col_keys]
        for col_idx, h_text in enumerate(headers_display, start=1):
            cell = ws.cell(row=4, column=col_idx, value=h_text)
            cell.font = header_font
            cell.fill = blue_column_header
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = cell_border

        # Populate Data Rows
        start_row = 5
        numeric_sums = {k: 0.0 for k in col_keys}
        has_numeric = {k: False for k in col_keys}

        for r_idx, row_dict in enumerate(rows, start=start_row):
            ws.row_dimensions[r_idx].height = 22
            is_alt = (r_idx % 2 == 0)
            row_fill = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid") if is_alt else PatternFill(fill_type=None)

            for col_idx, k in enumerate(col_keys, start=1):
                val = row_dict.get(k, "")
                cell = ws.cell(row=r_idx, column=col_idx)
                cell.font = data_font
                cell.fill = row_fill
                cell.border = cell_border

                if isinstance(val, (int, float)):
                    cell.value = val
                    has_numeric[k] = True
                    numeric_sums[k] += float(val)
                    cell.alignment = Alignment(horizontal="right", vertical="center")
                    if isinstance(val, float) or any(term in k for term in ["amount", "salary", "epf", "etf", "hours"]):
                        cell.number_format = '#,##0.00'
                    else:
                        cell.number_format = '#,##0'
                elif isinstance(val, str) and (val.replace(".", "", 1).isdigit() or (val.startswith("-") and val[1:].replace(".", "", 1).isdigit())):
                    try:
                        num = float(val)
                        cell.value = num
                        has_numeric[k] = True
                        numeric_sums[k] += num
                        cell.alignment = Alignment(horizontal="right", vertical="center")
                        cell.number_format = '#,##0.00' if "." in val else '#,##0'
                    except ValueError:
                        cell.value = val
                        cell.alignment = Alignment(horizontal="left", vertical="center")
                else:
                    cell.value = str(val) if val is not None else ""
                    if any(term in k.lower() for term in ["id", "number", "date", "status", "time"]):
                        cell.alignment = Alignment(horizontal="center", vertical="center")
                    else:
                        cell.alignment = Alignment(horizontal="left", vertical="center")

        end_data_row = start_row + len(rows) - 1

        # Add Total Row if data rows exist and at least one numeric column exists
        if len(rows) > 0 and any(has_numeric.values()):
            total_row = end_data_row + 1
            ws.row_dimensions[total_row].height = 24
            for col_idx, k in enumerate(col_keys, start=1):
                cell = ws.cell(row=total_row, column=col_idx)
                cell.font = total_font
                cell.fill = total_fill
                cell.border = total_border
                if col_idx == 1:
                    cell.value = "TOTAL"
                    cell.alignment = Alignment(horizontal="center", vertical="center")
                elif has_numeric[k]:
                    col_letter = get_column_letter(col_idx)
                    cell.value = f"=SUM({col_letter}5:{col_letter}{end_data_row})"
                    cell.number_format = '#,##0.00'
                    cell.alignment = Alignment(horizontal="right", vertical="center")
                else:
                    cell.value = ""

        # Auto fit column widths
        for col in ws.columns:
            vals = [str(c.value or "") for c in col if c.row > 2]
            max_len = max([len(v) for v in vals], default=10)
            ws.column_dimensions[get_column_letter(col[0].column)].width = max(max_len + 4, 13)

        out_path = Path(target_filepath)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        wb.save(str(out_path))
        return str(out_path)
