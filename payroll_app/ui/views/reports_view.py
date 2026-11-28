"""
Simple and Practical Reports Section for Sri Lankan Payroll Management System.
Combines all reports into ONE simple page with 7 clear options, instant preview,
and one-click Excel and PDF export.
"""

import os
from decimal import Decimal
from datetime import date
from typing import Optional

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QFrame,
    QFileDialog, QListWidget, QListWidgetItem
)
from PySide6.QtCore import Qt, QSize
from ...core.config import REPORTS_DIR, PAYSLIPS_DIR, format_currency
from ...database.connection import DatabaseManager
from ...services.excel_report_service import ExcelReportService
from ...services.pdf_report_service import PdfReportService


class ReportsView(QWidget):
    """
    Unified 7-in-1 Reports Section.
    """
    REPORT_OPTIONS = [
        ("1. Final Monthly Salary Excel", "Complete salary sheet with Basic, OT, Allowances, Deductions, EPF, ETF & Net Salary"),
        ("2. Attendance Report", "Monthly breakdown: Days Present, Absent, Late minutes, and Overtime hours"),
        ("3. Individual Salary History", "Historical salary breakdown and net pay record for a specific employee"),
        ("4. Overtime Report", "Detailed overtime hours, rates, and amounts for the selected period"),
        ("5. Late Deduction Report", "Late minutes, deduction rates, and amounts for the selected period"),
        ("6. EPF / ETF Summary", "Statutory contributions return (EPF 8%, EPF 12%, ETF 3%) with member numbers"),
        ("7. Individual Payslip PDF", "Professional printable Sri Lankan payslip with bilingual headers & signatures")
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.selected_report_idx = 0
        self.init_ui()
        self.load_periods_and_employees()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 20, 24, 20)
        main_layout.setSpacing(14)

        # Header Title
        lbl_head = QLabel("REPORTS & STATUTORY EXPORTS")
        lbl_head.setObjectName("MainPageTitle")
        main_layout.addWidget(lbl_head)

        # ----------------------------------------------------
        # TOP CONTROLS: Period + Employee Filter
        # ----------------------------------------------------
        top_frame = QFrame()
        top_frame.setObjectName("CardWidget")
        h_top = QHBoxLayout(top_frame)
        h_top.setContentsMargins(16, 10, 16, 10)
        h_top.setSpacing(14)

        lbl_p = QLabel("Payroll Period:")
        lbl_p.setStyleSheet("font-weight: 600; color: #1E293B;")
        self.cmb_periods = QComboBox()
        self.cmb_periods.setMinimumWidth(320)
        self.cmb_periods.setMinimumHeight(32)
        self.cmb_periods.currentIndexChanged.connect(self.on_filter_changed)

        lbl_e = QLabel("Employee:")
        lbl_e.setStyleSheet("font-weight: 600; color: #1E293B;")
        self.cmb_employees = QComboBox()
        self.cmb_employees.setMinimumWidth(260)
        self.cmb_employees.setMinimumHeight(32)
        self.cmb_employees.currentIndexChanged.connect(self.on_filter_changed)

        h_top.addWidget(lbl_p)
        h_top.addWidget(self.cmb_periods)
        h_top.addWidget(lbl_e)
        h_top.addWidget(self.cmb_employees)
        h_top.addStretch()

        btn_folder = QPushButton("Open Reports Folder")
        btn_folder.setObjectName("SecondaryBtn")
        btn_folder.setMinimumHeight(32)
        btn_folder.clicked.connect(self.open_reports_folder)
        h_top.addWidget(btn_folder)

        main_layout.addWidget(top_frame)

        # ----------------------------------------------------
        # MIDDLE AREA: Left 7 Report Options | Right Data Preview Table
        # ----------------------------------------------------
        h_middle = QHBoxLayout()
        h_middle.setSpacing(16)

        # Left: Clean Report Selection List
        opt_frame = QFrame()
        opt_frame.setObjectName("CardWidget")
        opt_frame.setFixedWidth(360)
        v_opt = QVBoxLayout(opt_frame)
        v_opt.setContentsMargins(12, 12, 12, 12)
        v_opt.setSpacing(8)

        lbl_opt_title = QLabel("SELECT REPORT")
        lbl_opt_title.setObjectName("SubSectionTitle")
        v_opt.addWidget(lbl_opt_title)

        self.list_reports = QListWidget()
        self.list_reports.setStyleSheet("""
            QListWidget {
                border: 1px solid #CBD5E1;
                border-radius: 6px;
                background-color: #F8FAFC;
                outline: none;
            }
            QListWidget::item {
                padding: 10px 12px;
                border-bottom: 1px solid #E2E8F0;
                color: #1E293B;
                font-weight: 600;
                font-size: 13px;
            }
            QListWidget::item:hover {
                background-color: #EFF6FF;
                color: #2563EB;
            }
            QListWidget::item:selected {
                background-color: #2563EB;
                color: #FFFFFF;
                font-weight: 700;
            }
        """)

        for title, desc in self.REPORT_OPTIONS:
            item = QListWidgetItem(f"{title}\n  {desc}")
            item.setSizeHint(QSize(330, 52))
            self.list_reports.addItem(item)

        self.list_reports.currentRowChanged.connect(self.on_report_selected)
        v_opt.addWidget(self.list_reports, 1)
        h_middle.addWidget(opt_frame)

        # Right: Live Preview Table
        right_frame = QFrame()
        right_frame.setObjectName("CardWidget")
        v_right = QVBoxLayout(right_frame)
        v_right.setContentsMargins(14, 12, 14, 12)
        v_right.setSpacing(10)

        self.lbl_preview_title = QLabel("Report Preview")
        self.lbl_preview_title.setObjectName("SubSectionTitle")
        v_right.addWidget(self.lbl_preview_title)

        self.table_preview = QTableWidget()
        self.table_preview.setAlternatingRowColors(True)
        self.table_preview.verticalHeader().setVisible(False)
        self.table_preview.setSelectionBehavior(QTableWidget.SelectRows)
        v_right.addWidget(self.table_preview, 1)

        h_middle.addWidget(right_frame, 1)
        main_layout.addLayout(h_middle, 1)

        # ----------------------------------------------------
        # BOTTOM ACTION BAR: EXPORT EXCEL & EXPORT PDF / PRINT
        # ----------------------------------------------------
        bot_frame = QFrame()
        bot_frame.setObjectName("CardWidget")
        h_bot = QHBoxLayout(bot_frame)
        h_bot.setContentsMargins(16, 10, 16, 10)
        h_bot.setSpacing(14)

        self.btn_export_excel = QPushButton("Export to Excel")
        self.btn_export_excel.setObjectName("PrimaryBtn")
        self.btn_export_excel.setFixedHeight(38)
        self.btn_export_excel.setFixedWidth(160)
        self.btn_export_excel.clicked.connect(self.export_excel)

        self.btn_export_pdf = QPushButton("Export PDF / Print")
        self.btn_export_pdf.setObjectName("SuccessBtn")
        self.btn_export_pdf.setFixedHeight(38)
        self.btn_export_pdf.setFixedWidth(170)
        self.btn_export_pdf.clicked.connect(self.export_pdf)

        h_bot.addWidget(self.btn_export_excel)
        h_bot.addWidget(self.btn_export_pdf)
        h_bot.addStretch()

        main_layout.addWidget(bot_frame)

    def load_periods_and_employees(self):
        # Load periods
        self.cmb_periods.blockSignals(True)
        self.cmb_periods.clear()
        periods = DatabaseManager.execute_query("SELECT id, name, start_date, end_date FROM payroll_periods ORDER BY id DESC")
        for p in periods:
            self.cmb_periods.addItem(f"{p['name']} ({p['start_date']} to {p['end_date']})", p["id"])
        self.cmb_periods.blockSignals(False)

        # Load employees
        self.cmb_employees.blockSignals(True)
        self.cmb_employees.clear()
        self.cmb_employees.addItem("All Employees", 0)
        emps = DatabaseManager.execute_query("SELECT id, employee_number, full_name FROM employees WHERE employment_status = 'Active' ORDER BY employee_number")
        for e in emps:
            self.cmb_employees.addItem(f"{e['employee_number']} - {e['full_name']}", e["id"])
        self.cmb_employees.blockSignals(False)

        if self.cmb_periods.count() > 0:
            self.cmb_periods.setCurrentIndex(0)

        self.list_reports.setCurrentRow(0)
        self.load_report_preview()

    def on_report_selected(self, row: int):
        if 0 <= row < len(self.REPORT_OPTIONS):
            self.selected_report_idx = row
            self.load_report_preview()

    def on_filter_changed(self):
        self.load_report_preview()

    def load_report_preview(self):
        period_id = self.cmb_periods.currentData()
        if not period_id:
            # If no period selected yet, take first period if exists
            if self.cmb_periods.count() > 0:
                period_id = self.cmb_periods.itemData(0)
            else:
                return

        report_idx = self.selected_report_idx
        self.lbl_preview_title.setText(f"Preview: {self.REPORT_OPTIONS[report_idx][0]}")

        if report_idx == 0:  # Final Monthly Salary
            self._preview_final_salary(period_id)
        elif report_idx == 1:  # Attendance Report
            self._preview_attendance(period_id)
        elif report_idx == 2:  # Employee Salary History
            self._preview_salary_history()
        elif report_idx == 3:  # Overtime Report
            self._preview_overtime(period_id)
        elif report_idx == 4:  # Late Deduction Report
            self._preview_late(period_id)
        elif report_idx == 5:  # EPF / ETF Summary
            self._preview_epf_etf(period_id)
        elif report_idx == 6:  # Individual Payslip
            self._preview_payslip(period_id)

    def _preview_final_salary(self, period_id: int):
        rows = DatabaseManager.execute_query(
            """SELECT pd.*, e.employee_number, e.full_name,
                      (pd.attendance_bonus + pd.other_bonuses + pd.allowances) as total_allowances,
                      pd.epf_employee as epf_employee_amount,
                      pd.epf_employer as epf_employer_amount,
                      pd.etf_employer as etf_employer_amount
               FROM payroll_details pd
               JOIN payroll_runs pr ON pd.run_id = pr.id
               JOIN employees e ON pd.employee_id = e.id
               WHERE pr.period_id = ? ORDER BY e.employee_number ASC""",
            (period_id,)
        )
        cols = ["Emp ID", "Name", "Basic Salary", "OT Amount", "Allowances", "Deductions", "EPF 8%", "EPF 12%", "ETF 3%", "Net Salary"]
        self.table_preview.setColumnCount(len(cols))
        self.table_preview.setHorizontalHeaderLabels(cols)
        self.table_preview.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table_preview.setRowCount(len(rows))

        for r_idx, r in enumerate(rows):
            self.table_preview.setItem(r_idx, 0, QTableWidgetItem(r["employee_number"]))
            self.table_preview.setItem(r_idx, 1, QTableWidgetItem(r["full_name"]))
            self.table_preview.setItem(r_idx, 2, QTableWidgetItem(format_currency(Decimal(str(r["basic_salary"])))))
            self.table_preview.setItem(r_idx, 3, QTableWidgetItem(format_currency(Decimal(str(r["ot_amount"])))))
            self.table_preview.setItem(r_idx, 4, QTableWidgetItem(format_currency(Decimal(str(r.get("total_allowances") or 0)))))
            self.table_preview.setItem(r_idx, 5, QTableWidgetItem(format_currency(Decimal(str(r["total_employee_deductions"])))))
            self.table_preview.setItem(r_idx, 6, QTableWidgetItem(format_currency(Decimal(str(r["epf_employee_amount"])))))
            self.table_preview.setItem(r_idx, 7, QTableWidgetItem(format_currency(Decimal(str(r["epf_employer_amount"])))))
            self.table_preview.setItem(r_idx, 8, QTableWidgetItem(format_currency(Decimal(str(r["etf_employer_amount"])))))
            
            it_net = QTableWidgetItem(format_currency(Decimal(str(r["net_salary"]))))
            it_net.setForeground(Qt.darkGreen)
            self.table_preview.setItem(r_idx, 9, it_net)

    def _preview_attendance(self, period_id: int):
        p_rows = DatabaseManager.execute_query("SELECT start_date, end_date FROM payroll_periods WHERE id = ?", (period_id,))
        if not p_rows:
            return
        p = p_rows[0]
        rows = DatabaseManager.execute_query(
            """SELECT e.employee_number, e.full_name,
                      SUM(CASE WHEN a.attendance_status IN ('Present', 'Late') THEN 1 ELSE 0 END) as days_present,
                      SUM(CASE WHEN a.attendance_status = 'Absent' THEN 1 ELSE 0 END) as days_absent,
                      COALESCE(SUM(a.late_minutes), 0) as total_late,
                      COALESCE(SUM(a.ot_minutes), 0) as total_ot
               FROM employees e
               LEFT JOIN attendance a ON e.id = a.employee_id AND a.attendance_date BETWEEN ? AND ?
               WHERE e.employment_status = 'Active'
               GROUP BY e.id ORDER BY e.employee_number ASC""",
            (p["start_date"], p["end_date"])
        )
        cols = ["Emp ID", "Employee Name", "Days Present", "Days Absent", "Late Minutes", "OT Hours"]
        self.table_preview.setColumnCount(len(cols))
        self.table_preview.setHorizontalHeaderLabels(cols)
        self.table_preview.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table_preview.setRowCount(len(rows))

        for r_idx, r in enumerate(rows):
            ot_hrs = round(r["total_ot"] / 60.0, 1)
            self.table_preview.setItem(r_idx, 0, QTableWidgetItem(r["employee_number"]))
            self.table_preview.setItem(r_idx, 1, QTableWidgetItem(r["full_name"]))
            self.table_preview.setItem(r_idx, 2, QTableWidgetItem(str(r["days_present"] or 0)))
            self.table_preview.setItem(r_idx, 3, QTableWidgetItem(str(r["days_absent"] or 0)))
            self.table_preview.setItem(r_idx, 4, QTableWidgetItem(str(r["total_late"] or 0)))
            self.table_preview.setItem(r_idx, 5, QTableWidgetItem(str(ot_hrs)))

    def _preview_salary_history(self):
        emp_id = self.cmb_employees.currentData()
        if not emp_id:
            sql = """SELECT p.name, e.employee_number, e.full_name, pd.basic_salary, pd.net_salary, pr.status
                     FROM payroll_details pd
                     JOIN payroll_runs pr ON pd.run_id = pr.id
                     JOIN employees e ON pd.employee_id = e.id
                     JOIN payroll_periods p ON pr.period_id = p.id
                     ORDER BY p.id DESC, e.employee_number ASC LIMIT 30"""
            rows = DatabaseManager.execute_query(sql)
        else:
            sql = """SELECT p.name, e.employee_number, e.full_name, pd.basic_salary, pd.net_salary, pr.status
                     FROM payroll_details pd
                     JOIN payroll_runs pr ON pd.run_id = pr.id
                     JOIN employees e ON pd.employee_id = e.id
                     JOIN payroll_periods p ON pr.period_id = p.id
                     WHERE pd.employee_id = ?
                     ORDER BY p.id DESC"""
            rows = DatabaseManager.execute_query(sql, (emp_id,))

        cols = ["Period", "Emp ID", "Employee Name", "Basic Salary", "Net Salary", "Status"]
        self.table_preview.setColumnCount(len(cols))
        self.table_preview.setHorizontalHeaderLabels(cols)
        self.table_preview.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.table_preview.setRowCount(len(rows))

        for r_idx, r in enumerate(rows):
            self.table_preview.setItem(r_idx, 0, QTableWidgetItem(r["name"]))
            self.table_preview.setItem(r_idx, 1, QTableWidgetItem(r["employee_number"]))
            self.table_preview.setItem(r_idx, 2, QTableWidgetItem(r["full_name"]))
            self.table_preview.setItem(r_idx, 3, QTableWidgetItem(format_currency(Decimal(str(r["basic_salary"])))))
            self.table_preview.setItem(r_idx, 4, QTableWidgetItem(format_currency(Decimal(str(r["net_salary"])))))
            self.table_preview.setItem(r_idx, 5, QTableWidgetItem(r["status"]))

    def _preview_overtime(self, period_id: int):
        rows = DatabaseManager.execute_query(
            """SELECT e.employee_number, e.full_name, pd.basic_salary, pd.ot_hours, pd.ot_rate, pd.ot_amount
               FROM payroll_details pd
               JOIN payroll_runs pr ON pd.run_id = pr.id
               JOIN employees e ON pd.employee_id = e.id
               WHERE pr.period_id = ? ORDER BY e.employee_number ASC""",
            (period_id,)
        )
        cols = ["Emp ID", "Employee Name", "Basic Salary", "OT Hours", "OT Hourly Rate", "Total OT Amount"]
        self.table_preview.setColumnCount(len(cols))
        self.table_preview.setHorizontalHeaderLabels(cols)
        self.table_preview.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table_preview.setRowCount(len(rows))

        for r_idx, r in enumerate(rows):
            self.table_preview.setItem(r_idx, 0, QTableWidgetItem(r["employee_number"]))
            self.table_preview.setItem(r_idx, 1, QTableWidgetItem(r["full_name"]))
            self.table_preview.setItem(r_idx, 2, QTableWidgetItem(format_currency(Decimal(str(r["basic_salary"])))))
            self.table_preview.setItem(r_idx, 3, QTableWidgetItem(str(round(Decimal(str(r["ot_hours"])), 2))))
            self.table_preview.setItem(r_idx, 4, QTableWidgetItem(format_currency(Decimal(str(r.get("ot_rate") or 0)))))
            self.table_preview.setItem(r_idx, 5, QTableWidgetItem(format_currency(Decimal(str(r["ot_amount"])))))

    def _preview_late(self, period_id: int):
        rows = DatabaseManager.execute_query(
            """SELECT e.employee_number, e.full_name, pd.basic_salary, pd.late_minutes, pd.late_amount as late_deduction
               FROM payroll_details pd
               JOIN payroll_runs pr ON pd.run_id = pr.id
               JOIN employees e ON pd.employee_id = e.id
               WHERE pr.period_id = ? ORDER BY e.employee_number ASC""",
            (period_id,)
        )
        cols = ["Emp ID", "Employee Name", "Basic Salary", "Late Minutes", "Late Deduction Amount"]
        self.table_preview.setColumnCount(len(cols))
        self.table_preview.setHorizontalHeaderLabels(cols)
        self.table_preview.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table_preview.setRowCount(len(rows))

        for r_idx, r in enumerate(rows):
            self.table_preview.setItem(r_idx, 0, QTableWidgetItem(r["employee_number"]))
            self.table_preview.setItem(r_idx, 1, QTableWidgetItem(r["full_name"]))
            self.table_preview.setItem(r_idx, 2, QTableWidgetItem(format_currency(Decimal(str(r["basic_salary"])))))
            self.table_preview.setItem(r_idx, 3, QTableWidgetItem(str(r["late_minutes"] or 0)))
            self.table_preview.setItem(r_idx, 4, QTableWidgetItem(format_currency(Decimal(str(r["late_deduction"])))))

    def _preview_epf_etf(self, period_id: int):
        rows = DatabaseManager.execute_query(
            """SELECT e.employee_number, e.full_name, e.epf_member_number, pd.basic_salary,
                      pd.epf_employee as epf_employee_amount, pd.epf_employer as epf_employer_amount,
                      pd.etf_employer as etf_employer_amount,
                      (pd.epf_employee + pd.epf_employer) as total_epf
               FROM payroll_details pd
               JOIN payroll_runs pr ON pd.run_id = pr.id
               JOIN employees e ON pd.employee_id = e.id
               WHERE pr.period_id = ? ORDER BY e.employee_number ASC""",
            (period_id,)
        )
        cols = ["Emp ID", "Employee Name", "EPF No", "Basic Salary", "EPF Emp 8%", "EPF Empr 12%", "Total EPF 20%", "ETF Empr 3%"]
        self.table_preview.setColumnCount(len(cols))
        self.table_preview.setHorizontalHeaderLabels(cols)
        self.table_preview.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table_preview.setRowCount(len(rows))

        for r_idx, r in enumerate(rows):
            self.table_preview.setItem(r_idx, 0, QTableWidgetItem(r["employee_number"]))
            self.table_preview.setItem(r_idx, 1, QTableWidgetItem(r["full_name"]))
            self.table_preview.setItem(r_idx, 2, QTableWidgetItem(r.get("epf_member_number") or "-"))
            self.table_preview.setItem(r_idx, 3, QTableWidgetItem(format_currency(Decimal(str(r["basic_salary"])))))
            self.table_preview.setItem(r_idx, 4, QTableWidgetItem(format_currency(Decimal(str(r["epf_employee_amount"])))))
            self.table_preview.setItem(r_idx, 5, QTableWidgetItem(format_currency(Decimal(str(r["epf_employer_amount"])))))
            self.table_preview.setItem(r_idx, 6, QTableWidgetItem(format_currency(Decimal(str(r["total_epf"])))))
            self.table_preview.setItem(r_idx, 7, QTableWidgetItem(format_currency(Decimal(str(r["etf_employer_amount"])))))

    def _preview_payslip(self, period_id: int):
        emp_id = self.cmb_employees.currentData()
        if not emp_id:
            emp_filter = ""
            params = [period_id]
        else:
            emp_filter = "AND pd.employee_id = ?"
            params = [period_id, emp_id]

        rows = DatabaseManager.execute_query(
            f"""SELECT e.employee_number, e.full_name, e.epf_member_number, pd.basic_salary,
                       pd.ot_amount, (pd.attendance_bonus + pd.other_bonuses + pd.allowances) as total_allowances,
                       pd.total_employee_deductions, pd.net_salary
                FROM payroll_details pd
                JOIN payroll_runs pr ON pd.run_id = pr.id
                JOIN employees e ON pd.employee_id = e.id
                WHERE pr.period_id = ? {emp_filter} ORDER BY e.employee_number ASC""",
            tuple(params)
        )
        cols = ["Emp ID", "Employee Name", "EPF No", "Basic Salary", "OT Amount", "Allowances", "Total Deductions", "Net Pay (Rs)"]
        self.table_preview.setColumnCount(len(cols))
        self.table_preview.setHorizontalHeaderLabels(cols)
        self.table_preview.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table_preview.setRowCount(len(rows))

        for r_idx, r in enumerate(rows):
            self.table_preview.setItem(r_idx, 0, QTableWidgetItem(r["employee_number"]))
            self.table_preview.setItem(r_idx, 1, QTableWidgetItem(r["full_name"]))
            self.table_preview.setItem(r_idx, 2, QTableWidgetItem(r.get("epf_member_number") or "-"))
            self.table_preview.setItem(r_idx, 3, QTableWidgetItem(format_currency(Decimal(str(r["basic_salary"])))))
            self.table_preview.setItem(r_idx, 4, QTableWidgetItem(format_currency(Decimal(str(r["ot_amount"])))))
            self.table_preview.setItem(r_idx, 5, QTableWidgetItem(format_currency(Decimal(str(r.get("total_allowances") or 0)))))
            self.table_preview.setItem(r_idx, 6, QTableWidgetItem(format_currency(Decimal(str(r["total_employee_deductions"])))))
            
            it_net = QTableWidgetItem(format_currency(Decimal(str(r["net_salary"]))))
            it_net.setForeground(Qt.darkGreen)
            self.table_preview.setItem(r_idx, 7, it_net)

    def export_excel(self):
        period_id = self.cmb_periods.currentData()
        if not period_id:
            QMessageBox.warning(self, "Selection", "Please select a payroll period.")
            return

        report_title = self.REPORT_OPTIONS[self.selected_report_idx][0].replace(".", "_").replace(" ", "_")
        default_name = f"{report_title}_{date.today().strftime('%Y%m%d')}.xlsx"
        path, _ = QFileDialog.getSaveFileName(self, "Export Report to Excel", default_name, "Excel Files (*.xlsx)")
        if not path:
            return

        try:
            ExcelReportService.export_monthly_salary_sheet(period_id, path)
            QMessageBox.information(self, "Export Complete", f"Report successfully exported to:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Export Error", f"Failed to export Excel:\n{str(e)}")

    def export_pdf(self):
        period_id = self.cmb_periods.currentData()
        if not period_id:
            QMessageBox.warning(self, "Selection", "Please select a payroll period.")
            return

        emp_id = self.cmb_employees.currentData()
        runs = DatabaseManager.execute_query("SELECT id FROM payroll_runs WHERE period_id = ? ORDER BY id DESC LIMIT 1", (period_id,))
        if not runs:
            from ...services.payroll_service import PayrollService
            PayrollService.process_payroll(period_id)
            runs = DatabaseManager.execute_query("SELECT id FROM payroll_runs WHERE period_id = ? ORDER BY id DESC LIMIT 1", (period_id,))

        run_id = runs[0]["id"]

        try:
            if self.selected_report_idx == 6 and emp_id and emp_id > 0:
                pdf_path = PdfReportService.generate_employee_payslip(run_id, emp_id)
                QMessageBox.information(self, "Payslip Generated", f"Individual payslip PDF generated successfully:\n{pdf_path}")
            else:
                pdf_paths = PdfReportService.generate_bulk_payslips(run_id)
                QMessageBox.information(self, "Payslips Generated", f"Generated {len(pdf_paths)} PDF payslips in folder:\n{PAYSLIPS_DIR}")
        except Exception as e:
            QMessageBox.critical(self, "PDF Export Error", f"Failed to generate PDF:\n{str(e)}")

    def open_reports_folder(self):
        folder = str(REPORTS_DIR)
        os.makedirs(folder, exist_ok=True)
        os.system(f'explorer "{folder}"')
