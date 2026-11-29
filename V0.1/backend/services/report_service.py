import io
from typing import List, Dict, Any, Optional
from datetime import datetime
from ..database.connection import get_connection
from .payroll_service import PayrollService

class ReportService:
    @staticmethod
    def get_dashboard_summary() -> Dict[str, Any]:
        """
        Dashboard stats:
        - Total active employees
        - Employees who have attendance records today
        - Current payroll period
        - Last completed payroll summary
        """
        conn = get_connection()
        try:
            today_str = datetime.now().strftime("%Y-%m-%d")

            # Active employees count
            active_emp = conn.execute("SELECT count(*) FROM employees WHERE employment_status = 'Active'").fetchone()[0]

            # Today's attendance count
            today_att = conn.execute("""
                SELECT count(*) FROM attendance
                WHERE attendance_date = ? AND (in_time IS NOT NULL OR out_time IS NOT NULL)
            """, (today_str,)).fetchone()[0]

            # Current active/draft period
            curr_period = conn.execute("""
                SELECT * FROM payroll_periods ORDER BY start_date DESC LIMIT 1
            """).fetchone()

            # Last completed/approved payroll run
            last_run = conn.execute("""
                SELECT pr.*, p.period_name, p.start_date, p.end_date
                FROM payroll_runs pr
                JOIN payroll_periods p ON pr.period_id = p.id
                WHERE pr.status = 'Approved'
                ORDER BY pr.run_date DESC, pr.id DESC LIMIT 1
            """).fetchone()

            return {
                "active_employees": active_emp,
                "today_attendance": today_att,
                "current_period": dict(curr_period) if curr_period else None,
                "last_payroll_run": dict(last_run) if last_run else None,
                "today_date": today_str
            }
        finally:
            conn.close()

    @staticmethod
    def get_report_data(report_type: str, period_id: Optional[int] = None, start_date: Optional[str] = None, end_date: Optional[str] = None) -> Dict[str, Any]:
        conn = get_connection()
        try:
            period_name = ""
            if period_id:
                p_row = conn.execute("SELECT start_date, end_date, period_name FROM payroll_periods WHERE id = ?", (period_id,)).fetchone()
                if p_row:
                    start_date = start_date or p_row["start_date"]
                    end_date = end_date or p_row["end_date"]
                    period_name = p_row["period_name"]
            elif not start_date or not end_date:
                latest = conn.execute("SELECT id, start_date, end_date, period_name FROM payroll_periods ORDER BY start_date DESC LIMIT 1").fetchone()
                if latest:
                    period_id = latest["id"]
                    start_date = start_date or latest["start_date"]
                    end_date = end_date or latest["end_date"]
                    period_name = latest["period_name"]

            title_suffix = f" - {period_name} ({start_date} to {end_date})" if period_name else (f" ({start_date} to {end_date})" if start_date else "")

            if report_type == "payroll_summary":
                if not period_id:
                    p = conn.execute("SELECT id FROM payroll_periods ORDER BY start_date DESC LIMIT 1").fetchone()
                    period_id = p[0] if p else None
                if not period_id:
                    return {"title": "Payroll Summary", "rows": [], "totals": {}}
                data = PayrollService.calculate_payroll_preview(period_id)
                return {
                    "title": f"Payroll Summary - {data['period']['period_name']}",
                    "period": data["period"],
                    "rows": data["rows"],
                    "totals": data["totals"]
                }

            elif report_type == "attendance_summary":
                rows = conn.execute("""
                    SELECT e.employee_number, e.full_name as employee_name,
                           count(a.id) as total_days_recorded,
                           sum(CASE WHEN (a.in_time IS NOT NULL OR a.out_time IS NOT NULL) THEN 1 ELSE 0 END) as present_days,
                           coalesce(sum(a.late_minutes), 0) as total_late_minutes,
                           round(coalesce(sum(a.ot_hours), 0.0), 2) as total_ot_hours,
                           round(coalesce(sum(a.working_hours), 0.0), 2) as total_working_hours
                    FROM employees e
                    LEFT JOIN attendance a ON e.id = a.employee_id AND a.attendance_date BETWEEN ? AND ?
                    WHERE e.employment_status = 'Active'
                    GROUP BY e.id
                    ORDER BY e.employee_number ASC
                """, (start_date or "2020-01-01", end_date or "2030-12-31")).fetchall()
                return {
                    "title": f"Attendance Summary{title_suffix}",
                    "rows": [dict(r) for r in rows]
                }

            elif report_type == "late_report":
                rows = conn.execute("""
                    SELECT a.attendance_date, e.employee_number, e.full_name as employee_name,
                           a.in_time, a.out_time, a.late_minutes
                    FROM attendance a
                    JOIN employees e ON a.employee_id = e.id
                    WHERE a.late_minutes > 0 AND a.attendance_date BETWEEN ? AND ?
                    ORDER BY a.attendance_date DESC, a.late_minutes DESC
                """, (start_date or "2020-01-01", end_date or "2030-12-31")).fetchall()
                return {
                    "title": f"Late Attendance Report{title_suffix}",
                    "rows": [dict(r) for r in rows]
                }

            elif report_type == "ot_report":
                rows = conn.execute("""
                    SELECT a.attendance_date, e.employee_number, e.full_name as employee_name,
                           a.in_time, a.out_time, a.ot_hours
                    FROM attendance a
                    JOIN employees e ON a.employee_id = e.id
                    WHERE a.ot_hours > 0 AND a.attendance_date BETWEEN ? AND ?
                    ORDER BY a.attendance_date DESC, a.ot_hours DESC
                """, (start_date or "2020-01-01", end_date or "2030-12-31")).fetchall()
                return {
                    "title": f"Overtime Hours Report{title_suffix}",
                    "rows": [dict(r) for r in rows]
                }

            elif report_type == "deductions_report":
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
                elif start_date and end_date:
                    query += " AND d.deduction_date BETWEEN ? AND ?"
                    params.extend([start_date, end_date])
                query += " ORDER BY d.deduction_date DESC"
                rows = conn.execute(query, params).fetchall()
                return {
                    "title": f"Advances and Loans Report{title_suffix}",
                    "rows": [dict(r) for r in rows]
                }

            elif report_type == "bonuses_report":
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
                elif start_date and end_date:
                    query += " AND b.effective_date BETWEEN ? AND ?"
                    params.extend([start_date, end_date])
                query += " ORDER BY b.effective_date DESC"
                rows = conn.execute(query, params).fetchall()
                return {
                    "title": "Bonuses and Allowances Report",
                    "rows": [dict(r) for r in rows]
                }

            elif report_type == "epf_etf_summary":
                if not period_id:
                    p = conn.execute("SELECT id FROM payroll_periods ORDER BY start_date DESC LIMIT 1").fetchone()
                    period_id = p[0] if p else None
                if not period_id:
                    return {"title": "EPF/ETF Summary", "rows": [], "totals": {}}
                data = PayrollService.calculate_payroll_preview(period_id)
                epf_rows = []
                for r in data["rows"]:
                    epf_rows.append({
                        "employee_number": r["employee_number"],
                        "employee_name": r["employee_name"],
                        "epf_base": r["epf_base"],
                        "employee_epf": r["employee_epf"],
                        "employer_epf": r["employer_epf"],
                        "employer_etf": r["employer_etf"],
                        "total_epf": round(r["employee_epf"] + r["employer_epf"], 2),
                        "total_contributions": r["total_contributions"]
                    })
                return {
                    "title": f"EPF/ETF Statutory Remittance Summary - {data['period']['period_name']}",
                    "period": data["period"],
                    "rows": epf_rows,
                    "totals": {
                        "total_employee_epf": data["totals"]["total_employee_epf"],
                        "total_employer_epf": data["totals"]["total_employer_epf"],
                        "total_employer_etf": data["totals"]["total_employer_etf"],
                        "total_contributions": data["totals"]["total_contributions"]
                    }
                }

            return {"title": "Report", "rows": []}
        finally:
            conn.close()

    @staticmethod
    def generate_pdf_payslip(employee_id: int, period_id: int, output_filepath: str) -> str:
        """
        Generates individual employee payslip PDF using ReportLab.
        """
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib import colors

        calc_data = PayrollService.calculate_payroll_preview(period_id)
        period = calc_data["period"]
        emp_row = next((r for r in calc_data["rows"] if r["employee_id"] == employee_id), None)
        if not emp_row:
            raise ValueError("Employee not found in selected payroll period.")

        conn = get_connection()
        comp = conn.execute("SELECT * FROM companies LIMIT 1").fetchone()
        conn.close()

        doc = SimpleDocTemplate(output_filepath, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
        elements = []
        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            name='DocTitle',
            fontName='Helvetica-Bold',
            fontSize=16,
            textColor=colors.HexColor("#172554"),
            alignment=1
        )
        sub_style = ParagraphStyle(
            name='DocSub',
            fontName='Helvetica',
            fontSize=10,
            textColor=colors.HexColor("#64748B"),
            alignment=1
        )
        section_style = ParagraphStyle(
            name='SecTitle',
            fontName='Helvetica-Bold',
            fontSize=11,
            textColor=colors.HexColor("#1E293B")
        )

        # Header
        elements.append(Paragraph(comp["name"] if comp else "Payroll Management System", title_style))
        elements.append(Paragraph(f"Salary Payslip - {period['period_name']} ({period['start_date']} to {period['end_date']})", sub_style))
        elements.append(Spacer(1, 15))

        # Employee Info Table
        info_data = [
            [Paragraph("<b>Employee ID:</b>", styles['Normal']), emp_row["employee_number"],
             Paragraph("<b>Designation:</b>", styles['Normal']), emp_row["designation"]],
            [Paragraph("<b>Employee Name:</b>", styles['Normal']), emp_row["employee_name"],
             Paragraph("<b>Working Days:</b>", styles['Normal']), f"{emp_row['present_days']} / {emp_row['working_days_divisor']}"]]
        info_table = Table(info_data, colWidths=[100, 160, 100, 160])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F8FAFC")),
            ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#E2E8F0")),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 4),
            ('TOPPADDING', (0,0), (-1,-1), 4),
        ]))
        elements.append(info_table)
        elements.append(Spacer(1, 15))

        # Earnings & Deductions Table
        currency_sym = "Rs. "
        pay_data = [
            [Paragraph("<b>EARNINGS</b>", section_style), Paragraph("<b>AMOUNT</b>", section_style),
             Paragraph("<b>DEDUCTIONS</b>", section_style), Paragraph("<b>AMOUNT</b>", section_style)],
            ["Basic Monthly Salary", f"{currency_sym}{emp_row['basic_salary']:,.2f}",
             f"Late Deduction ({emp_row['late_minutes']} mins)", f"{currency_sym}{emp_row['late_deduction']:,.2f}"],
            [f"Overtime ({emp_row['ot_hours']:.1f} hrs)", f"{currency_sym}{emp_row['ot_amount']:,.2f}",
             "Salary Advance", f"{currency_sym}{emp_row['advance_deduction']:,.2f}"],
            ["Attendance Bonus", f"{currency_sym}{emp_row['attendance_bonus']:,.2f}",
             "Loan Installment", f"{currency_sym}{emp_row['loan_deduction']:,.2f}"],
            ["Other Bonuses", f"{currency_sym}{emp_row['other_bonuses']:,.2f}",
             "Other Deductions", f"{currency_sym}{emp_row['other_deductions']:,.2f}"],
            ["Allowances", f"{currency_sym}{emp_row['allowances']:,.2f}",
             f"Employee EPF ({emp_row['employee_epf_rate']*100:.0f}%)", f"{currency_sym}{emp_row['employee_epf']:,.2f}"],
            [Paragraph("<b>TOTAL GROSS EARNINGS</b>", section_style), f"<b>{currency_sym}{emp_row['gross_earnings']:,.2f}</b>",
             Paragraph("<b>TOTAL DEDUCTIONS</b>", section_style), f"<b>{currency_sym}{emp_row['total_deductions']:,.2f}</b>"],
            [Paragraph("<b>NET PAYABLE SALARY</b>", title_style), f"<b>{currency_sym}{emp_row['net_salary']:,.2f}</b>", "", ""]
        ]
        pay_table = Table(pay_data, colWidths=[150, 110, 150, 110])
        pay_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#E2E8F0")),
            ('BACKGROUND', (0,6), (-1,6), colors.HexColor("#F1F5F9")),
            ('BACKGROUND', (0,7), (1,7), colors.HexColor("#DBEAFE")),
            ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#CBD5E1")),
            ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor("#E2E8F0")),
            ('ALIGN', (1,1), (1,-1), 'RIGHT'),
            ('ALIGN', (3,1), (3,-1), 'RIGHT'),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('TOPPADDING', (0,0), (-1,-1), 5),
            ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ]))
        elements.append(pay_table)
        elements.append(Spacer(1, 15))

        # Employer Contributions (Separated)
        elements.append(Paragraph("<b>Employer Statutory Contributions (Not Deducted From Salary):</b>", section_style))
        elements.append(Spacer(1, 4))
        empr_data = [
            [f"Employer EPF ({emp_row['employer_epf_rate']*100:.0f}%)", f"{currency_sym}{emp_row['employer_epf']:,.2f}",
             f"Employer ETF ({emp_row['employer_etf_rate']*100:.0f}%)", f"{currency_sym}{emp_row['employer_etf']:,.2f}",
             "Total Employer Contribution", f"{currency_sym}{(emp_row['employer_epf']+emp_row['employer_etf']):,.2f}"]
        ]
        empr_table = Table(empr_data, colWidths=[120, 60, 120, 60, 100, 60])
        empr_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F8FAFC")),
            ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#E2E8F0")),
            ('ALIGN', (1,0), (1,-1), 'RIGHT'),
            ('ALIGN', (3,0), (3,-1), 'RIGHT'),
            ('ALIGN', (5,0), (5,-1), 'RIGHT'),
            ('FONTSIZE', (0,0), (-1,-1), 8),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ]))
        elements.append(empr_table)
        elements.append(Spacer(1, 30))

        # Signatures
        sig_data = [
            ["..................................................", ".................................................."],
            ["Prepared / Verified By", "Employee Signature / Acknowledgement"]
        ]
        sig_table = Table(sig_data, colWidths=[260, 260])
        sig_table.setStyle(TableStyle([
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('FONTSIZE', (0,1), (-1,1), 9),
            ('TEXTCOLOR', (0,1), (-1,1), colors.HexColor("#64748B")),
        ]))
        elements.append(sig_table)

        doc.build(elements)
        return output_filepath
