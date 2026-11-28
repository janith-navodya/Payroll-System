"""
Reports and Analytics View.
Generates comprehensive Excel workbooks (11 Sheets per Part 21) and summaries:
- Master 11-Sheet Payroll Workbook
- EPF Monthly Return (Form C format)
- ETF Monthly Remittance Schedule
- APIT Inland Revenue Tax Summary
- Employer Cost and Attendance Analysis
"""

import os
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QFrame,
    QGridLayout, QFileDialog
)
from PySide6.QtCore import Qt
from ...core.config import REPORTS_DIR, format_currency
from ...database.connection import DatabaseManager
from ...services.excel_report_service import ExcelReportService


class ReportsView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        # Header Title
        h_bar = QHBoxLayout()
        v_title = QVBoxLayout()
        lbl_title = QLabel("Reports & Analytics")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: 700; color: #1B365D;")
        lbl_sub = QLabel("11-Sheet OpenPyXL Master Payroll Excel workbook, statutory returns and cost analytics")
        lbl_sub.setStyleSheet("font-size: 12px; color: #64748B;")
        v_title.addWidget(lbl_title)
        v_title.addWidget(lbl_sub)
        h_bar.addLayout(v_title)
        h_bar.addStretch()

        btn_master_excel = QPushButton("📊 Export Master 11-Sheet Excel Workbook")
        btn_master_excel.setStyleSheet("background-color: #10B981; font-size: 13px; padding: 9px 20px; font-weight: 700;")
        btn_master_excel.clicked.connect(self.export_master_excel)
        h_bar.addWidget(btn_master_excel)

        btn_folder = QPushButton("📁 Reports Folder")
        btn_folder.setObjectName("SecondaryBtn")
        btn_folder.clicked.connect(self.open_folder)
        h_bar.addWidget(btn_folder)

        layout.addLayout(h_bar)

        # Period Filter
        f_bar = QHBoxLayout()
        f_bar.addWidget(QLabel("Select Payroll Run for Reporting:"))
        self.cmb_runs = QComboBox()
        self.cmb_runs.currentIndexChanged.connect(self.load_report_preview)
        f_bar.addWidget(self.cmb_runs, 2)
        f_bar.addStretch()
        layout.addLayout(f_bar)

        # Sheets Description Banner
        banner = QFrame()
        banner.setObjectName("CardWidget")
        v_b = QVBoxLayout(banner)
        lbl_b_title = QLabel("Workbook Structure (11 Professional Sheets):")
        lbl_b_title.setStyleSheet("font-weight: 700; color: #1B365D; font-size: 13px;")
        v_b.addWidget(lbl_b_title)

        grid_s = QGridLayout()
        sheets_info = [
            ("Sheet 1: Final Salary Sheet", "All 28 columns with formulas, gross, net & signatures"),
            ("Sheet 2: Attendance Details", "Daily individual punch records, hours & status"),
            ("Sheet 3: Attendance Summary", "Present, absent, leave, late & OT totals"),
            ("Sheet 4: Deductions", "Categorized employee deductions breakdown"),
            ("Sheet 5: Bonuses & Allowances", "Attendance bonus, allowances & incentives"),
            ("Sheet 6: Loans & Advances", "Instalments, repayments & outstanding balances"),
            ("Sheet 7: EPF Summary", "Employee 8%, Employer 12%, Total 20% Return"),
            ("Sheet 8: ETF Summary", "Employer 3% remittance schedule & 0% employee"),
            ("Sheet 9: APIT Summary", "Taxable earnings, progressive slabs & tax"),
            ("Sheet 10: Employer Cost", "Gross pay, statutory contributions & total cost"),
            ("Sheet 11: Statutory Calendar Split", "Calendar-month allocation for custom periods"),
        ]
        for idx, (title, desc) in enumerate(sheets_info):
            lbl_st = QLabel(f"<b>{title}:</b> {desc}")
            lbl_st.setStyleSheet("font-size: 11.5px; color: #475569;")
            grid_s.addWidget(lbl_st, idx // 2, idx % 2)
        v_b.addLayout(grid_s)
        layout.addWidget(banner)

        # Preview Table
        lbl_prev = QLabel("Run Financial Metrics Preview")
        lbl_prev.setStyleSheet("font-size: 14px; font-weight: 700; color: #1B365D; margin-top: 8px;")
        layout.addWidget(lbl_prev)

        self.table_preview = QTableWidget()
        self.table_preview.setColumnCount(6)
        self.table_preview.setHorizontalHeaderLabels([
            "Total Employees", "Gross Earnings", "Total Deductions",
            "Net Salary Payable", "Total Employer Statutory", "Total Company Payroll Cost"
        ])
        self.table_preview.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_preview.setMaximumHeight(80)
        layout.addWidget(self.table_preview)

        layout.addStretch()
        self.load_runs()

    def load_runs(self):
        runs = DatabaseManager.execute_query(
            """
            SELECT r.*, p.name as period_name, p.start_date, p.end_date
            FROM payroll_runs r
            JOIN payroll_periods p ON r.period_id = p.id
            ORDER BY r.id DESC
            """
        )
        self.cmb_runs.clear()
        for r in runs:
            self.cmb_runs.addItem(f"Run #{r['id']}: {r['period_name']} ({r['start_date']} to {r['end_date']})", r["id"])

    def load_report_preview(self):
        run_id = self.cmb_runs.currentData()
        if not run_id:
            self.table_preview.setRowCount(0)
            return

        run = DatabaseManager.execute_query("SELECT * FROM payroll_runs WHERE id = ?", (run_id,))[0]
        self.table_preview.setRowCount(0)
        self.table_preview.insertRow(0)

        self.table_preview.setItem(0, 0, QTableWidgetItem(str(run["total_employees"])))
        self.table_preview.setItem(0, 1, QTableWidgetItem(format_currency(run["total_gross"])))
        self.table_preview.setItem(0, 2, QTableWidgetItem(format_currency(run["total_employee_deductions"])))

        net_item = QTableWidgetItem(format_currency(run["total_net"]))
        net_item.setForeground(Qt.darkGreen)
        self.table_preview.setItem(0, 3, net_item)

        self.table_preview.setItem(0, 4, QTableWidgetItem(format_currency(run["total_employer_statutory"])))
        self.table_preview.setItem(0, 5, QTableWidgetItem(format_currency(run["total_employer_cost"])))

    def export_master_excel(self):
        run_id = self.cmb_runs.currentData()
        if not run_id:
            QMessageBox.warning(self, "Warning", "Please select a payroll run to export.")
            return

        try:
            excel_path = ExcelReportService.generate_full_payroll_workbook(run_id)
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Information)
            msg.setWindowTitle("Master Excel Export Complete")
            msg.setText(f"Successfully generated all 11 sheets in Excel workbook:\n\n{excel_path}")
            btn_open = msg.addButton("Open File", QMessageBox.ActionRole)
            btn_ok = msg.addButton("OK", QMessageBox.AcceptRole)
            msg.exec()

            if msg.clickedButton() == btn_open:
                os.startfile(str(excel_path))
        except Exception as e:
            QMessageBox.critical(self, "Excel Generation Error", str(e))

    def open_folder(self):
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        os.startfile(str(REPORTS_DIR))
