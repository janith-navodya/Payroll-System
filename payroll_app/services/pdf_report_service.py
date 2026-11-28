"""
Individual and Bulk PDF Payslip Generator.
Uses ReportLab to render professional, branded Sri Lankan payslips with:
- Company Branding & Header
- Employee Identity & Statutory details (NIC, EPF Member No)
- Earnings Table (Basic, Allowances, Overtime, Bonuses)
- Employee Deductions Table (EPF 8%, APIT, Late, Loans, Advances)
- Net Pay Highlight Box
- Employer Contributions Section (EPF 12%, ETF 3%) explicitly separated
- English, Sinhala & Tamil label headers
- Signature & Verification Blocks
"""

from pathlib import Path
from typing import List, Dict, Any, Optional
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

from ..core.config import PAYSLIPS_DIR, COMPANY_DEFAULT_NAME, format_currency
from ..database.connection import DatabaseManager


class PdfReportService:
    @classmethod
    def generate_employee_payslip(cls, run_id: int, employee_id: int) -> Path:
        """Generate an individual PDF payslip for a given employee and payroll run."""
        PAYSLIPS_DIR.mkdir(parents=True, exist_ok=True)

        # Retrieve Data
        run = DatabaseManager.execute_query("SELECT * FROM payroll_runs WHERE id = ?", (run_id,))[0]
        period = DatabaseManager.execute_query("SELECT * FROM payroll_periods WHERE id = ?", (run["period_id"],))[0]
        companies = DatabaseManager.execute_query("SELECT * FROM companies LIMIT 1")
        company = companies[0] if companies else {
            "name": COMPANY_DEFAULT_NAME,
            "address": "Colombo, Sri Lanka",
            "phone": "+94 11 234 5678",
            "epf_employer_no": "E/45892"
        }

        det = DatabaseManager.execute_query(
            """
            SELECT d.*, e.employee_number, e.full_name, e.nic_number, e.epf_member_number,
                   e.etf_member_number, e.bank_name, e.bank_branch, e.bank_account_number,
                   dep.name as department_name, des.title as designation_title
            FROM payroll_details d
            JOIN employees e ON d.employee_id = e.id
            LEFT JOIN departments dep ON e.department_id = dep.id
            LEFT JOIN designations des ON e.designation_id = des.id
            WHERE d.run_id = ? AND d.employee_id = ?
            """,
            (run_id, employee_id)
        )[0]

        filename = f"Payslip_{det['employee_number']}_{period['name'].replace(' ', '_')}.pdf"
        filepath = PAYSLIPS_DIR / filename

        doc = SimpleDocTemplate(
            str(filepath),
            pagesize=A4,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36
        )

        styles = getSampleStyleSheet()

        # Custom Styles
        title_style = ParagraphStyle(
            'CompanyTitle',
            parent=styles['Heading1'],
            fontSize=16,
            leading=20,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#1B365D"),
            fontName="Helvetica-Bold"
        )
        subtitle_style = ParagraphStyle(
            'CompanySubtitle',
            parent=styles['Normal'],
            fontSize=9,
            leading=12,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#595959")
        )
        banner_style = ParagraphStyle(
            'PayslipBanner',
            parent=styles['Heading2'],
            fontSize=12,
            leading=15,
            alignment=TA_CENTER,
            textColor=colors.white,
            fontName="Helvetica-Bold"
        )
        cell_bold = ParagraphStyle('CellBold', fontName="Helvetica-Bold", fontSize=9, leading=11)
        cell_normal = ParagraphStyle('CellNormal', fontName="Helvetica", fontSize=9, leading=11)
        cell_right = ParagraphStyle('CellRight', fontName="Helvetica", fontSize=9, leading=11, alignment=TA_RIGHT)
        cell_right_bold = ParagraphStyle('CellRightBold', fontName="Helvetica-Bold", fontSize=9, leading=11, alignment=TA_RIGHT)

        elements = []

        # 1. Company Header
        elements.append(Paragraph(company["name"].upper(), title_style))
        elements.append(Paragraph(f"{company.get('address', '')} | Tel: {company.get('phone', '')} | EPF Reg No: {company.get('epf_employer_no', '')}", subtitle_style))
        elements.append(Spacer(1, 8))

        # Title Banner
        banner_table = Table([[Paragraph("SALARY PAYSLIP / වැටුප් පත්‍රිකාව / சம்பள அறிக்கை", banner_style)]], colWidths=[520], rowHeights=[24])
        banner_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#1B365D")),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        elements.append(banner_table)
        elements.append(Spacer(1, 10))

        # 2. Employee Info Table
        emp_info_data = [
            [
                Paragraph("<b>Employee ID:</b>", cell_normal), Paragraph(str(det["employee_number"]), cell_bold),
                Paragraph("<b>Payroll Period:</b>", cell_normal), Paragraph(f"{period['name']} ({period['start_date']} to {period['end_date']})", cell_bold)
            ],
            [
                Paragraph("<b>Full Name:</b>", cell_normal), Paragraph(str(det["full_name"]), cell_bold),
                Paragraph("<b>Designation:</b>", cell_normal), Paragraph(str(det["designation_title"] or "-"), cell_normal)
            ],
            [
                Paragraph("<b>NIC Number:</b>", cell_normal), Paragraph(str(det["nic_number"]), cell_normal),
                Paragraph("<b>Department:</b>", cell_normal), Paragraph(str(det["department_name"] or "-"), cell_normal)
            ],
            [
                Paragraph("<b>EPF Member No:</b>", cell_normal), Paragraph(str(det["epf_member_number"] or "-"), cell_bold),
                Paragraph("<b>Bank & Account:</b>", cell_normal), Paragraph(f"{det.get('bank_name', '')} - {det.get('bank_account_number', '')}", cell_normal)
            ]
        ]
        t_emp = Table(emp_info_data, colWidths=[90, 170, 90, 170])
        t_emp.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F2F5F9")),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#D3D3D3")),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E0E0E0")),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))
        elements.append(t_emp)
        elements.append(Spacer(1, 12))

        # 3. Earnings & Deductions Tables (Side by Side)
        earnings_rows = [
            [Paragraph("<b>EARNINGS / ඉපැයීම්</b>", cell_bold), Paragraph("<b>AMOUNT (LKR)</b>", cell_right_bold)],
            [Paragraph("Basic Salary", cell_normal), Paragraph(format_currency(det["basic_salary"]), cell_right)],
            [Paragraph(f"Overtime ({det['ot_hours']:.1f} hrs)", cell_normal), Paragraph(format_currency(det["ot_amount"]), cell_right)],
            [Paragraph("Attendance Bonus", cell_normal), Paragraph(format_currency(det["attendance_bonus"]), cell_right)],
            [Paragraph("Performance / Other Bonus", cell_normal), Paragraph(format_currency(det["other_bonuses"]), cell_right)],
            [Paragraph("Allowances (COLA / Transport)", cell_normal), Paragraph(format_currency(det["allowances"]), cell_right)],
            [Paragraph("<b>GROSS EARNINGS</b>", cell_bold), Paragraph(f"<b>{format_currency(det['gross_earnings'])}</b>", cell_right_bold)],
        ]

        deductions_rows = [
            [Paragraph("<b>DEDUCTIONS / අඩු කිරීම්</b>", cell_bold), Paragraph("<b>AMOUNT (LKR)</b>", cell_right_bold)],
            [Paragraph("EPF Employee (8%)", cell_normal), Paragraph(format_currency(det["epf_employee"]), cell_right)],
            [Paragraph("APIT Income Tax", cell_normal), Paragraph(format_currency(det["apit_tax"]), cell_right)],
            [Paragraph(f"Late Deduction ({det['late_minutes']} min)", cell_normal), Paragraph(format_currency(det["late_amount"]), cell_right)],
            [Paragraph("Loan Instalment", cell_normal), Paragraph(format_currency(det["loan_deduction"]), cell_right)],
            [Paragraph("Salary Advance Repayment", cell_normal), Paragraph(format_currency(det["advance_deduction"]), cell_right)],
            [Paragraph("Other / No Pay Deductions", cell_normal), Paragraph(format_currency(det["other_deductions"] + det["no_pay_deduction"]), cell_right)],
            [Paragraph("<b>TOTAL DEDUCTIONS</b>", cell_bold), Paragraph(f"<b>{format_currency(det['total_employee_deductions'])}</b>", cell_right_bold)],
        ]

        t_earn = Table(earnings_rows, colWidths=[150, 105])
        t_earn.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#EAEFF5")),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#B0C4DE")),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E6E6E6")),
            ('LINEBELOW', (0, -1), (-1, -1), 1.5, colors.HexColor("#1B365D")),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))

        t_ded = Table(deductions_rows, colWidths=[150, 105])
        t_ded.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#EAEFF5")),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#B0C4DE")),
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#E6E6E6")),
            ('LINEBELOW', (0, -1), (-1, -1), 1.5, colors.HexColor("#1B365D")),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))

        side_by_side = Table([[t_earn, t_ded]], colWidths=[255, 255])
        side_by_side.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ]))
        elements.append(side_by_side)
        elements.append(Spacer(1, 14))

        # 4. Net Salary Highlight Banner
        net_box = Table(
            [[
                Paragraph("<b>NET SALARY PAYABLE / ශුද්ධ වැටුප:</b>", ParagraphStyle('NetLabel', fontName="Helvetica-Bold", fontSize=12, textColor=colors.HexColor("#1B365D"))),
                Paragraph(f"<b>{format_currency(det['net_salary'])}</b>", ParagraphStyle('NetVal', fontName="Helvetica-Bold", fontSize=14, textColor=colors.HexColor("#006600"), alignment=TA_RIGHT))
            ]],
            colWidths=[300, 210]
        )
        net_box.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#DFF0D8")),
            ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#3C763D")),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 12),
            ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ]))
        elements.append(net_box)
        elements.append(Spacer(1, 12))

        # 5. Employer Statutory Contributions Section (Explicitly separated from employee deductions)
        empr_data = [
            [
                Paragraph("<b>EMPLOYER STATUTORY CONTRIBUTIONS (Company Expense / Not Deducted From Salary)</b>", cell_bold),
                Paragraph("", cell_normal)
            ],
            [
                Paragraph("EPF Employer Contribution (12%):", cell_normal),
                Paragraph(format_currency(det["epf_employer"]), cell_right)
            ],
            [
                Paragraph("ETF Employer Contribution (3%):", cell_normal),
                Paragraph(format_currency(det["etf_employer"]), cell_right)
            ],
            [
                Paragraph("<b>Total Employer Statutory Contribution:</b>", cell_bold),
                Paragraph(f"<b>{format_currency(det['total_employer_contributions'])}</b>", cell_right_bold)
            ]
        ]
        t_empr = Table(empr_data, colWidths=[350, 160])
        t_empr.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#F2F5F9")),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#B0C4DE")),
            ('LINEBELOW', (0, 0), (-1, 0), 1, colors.HexColor("#1B365D")),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))
        elements.append(t_empr)
        elements.append(Spacer(1, 24))

        # 6. Signatures Area
        sig_data = [
            [
                Paragraph("....................................................<br/><b>Prepared By / සකස් කළේ</b>", cell_bold),
                Paragraph("....................................................<br/><b>Authorized Signatory / බලයලත් අත්සන</b>", cell_bold),
                Paragraph("....................................................<br/><b>Employee Signature / සේවක අත්සන</b>", cell_bold)
            ]
        ]
        t_sig = Table(sig_data, colWidths=[170, 170, 170])
        t_sig.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ]))
        elements.append(t_sig)

        doc.build(elements)
        return filepath

    @classmethod
    def generate_bulk_payslips(cls, run_id: int) -> List[Path]:
        """Generate PDF payslips for all employees in a payroll run."""
        details = DatabaseManager.execute_query(
            "SELECT employee_id FROM payroll_details WHERE run_id = ?", (run_id,)
        )
        generated = []
        for d in details:
            p = cls.generate_employee_payslip(run_id, d["employee_id"])
            generated.append(p)
        return generated
