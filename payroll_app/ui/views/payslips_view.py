"""
Payslips Generation View.
Generates individual and bulk PDF payslips with official company branding,
three-language headers (English, Sinhala, Tamil), and statutory separation.
"""

import os
import subprocess
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QFileDialog
)
from PySide6.QtCore import Qt
from ...core.config import PAYSLIPS_DIR, format_currency
from ...database.connection import DatabaseManager
from ...services.pdf_report_service import PdfReportService


class PayslipsView(QWidget):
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
        lbl_title = QLabel("Payslips Management")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: 700; color: #1B365D;")
        lbl_sub = QLabel("Individual & Bulk PDF payslip generator with statutory EPF/ETF and tax breakdown")
        lbl_sub.setStyleSheet("font-size: 12px; color: #64748B;")
        v_title.addWidget(lbl_title)
        v_title.addWidget(lbl_sub)
        h_bar.addLayout(v_title)
        h_bar.addStretch()

        btn_bulk_pdf = QPushButton("📄 Generate Bulk Payslips (All Employees)")
        btn_bulk_pdf.setStyleSheet("background-color: #0D9488; font-size: 13px; padding: 8px 18px;")
        btn_bulk_pdf.clicked.connect(self.generate_bulk_pdf)
        h_bar.addWidget(btn_bulk_pdf)

        btn_folder = QPushButton("📁 Open Payslips Folder")
        btn_folder.setObjectName("SecondaryBtn")
        btn_folder.clicked.connect(self.open_folder)
        h_bar.addWidget(btn_folder)

        layout.addLayout(h_bar)

        # Filter Controls
        f_bar = QHBoxLayout()
        f_bar.addWidget(QLabel("Select Payroll Run:"))
        self.cmb_runs = QComboBox()
        self.cmb_runs.currentIndexChanged.connect(self.load_employees)
        f_bar.addWidget(self.cmb_runs, 2)
        f_bar.addStretch()

        layout.addLayout(f_bar)

        # Employee Table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "Emp ID", "Emp No", "Full Name", "Basic Salary",
            "Gross Earnings", "Total Deductions", "Net Salary", "Payslip PDF"
        ])
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        for col in [0, 1, 3, 4, 5, 6, 7]:
            self.table.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeToContents)
        layout.addWidget(self.table)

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
            self.cmb_runs.addItem(f"Run #{r['id']}: {r['period_name']} ({r['start_date']} to {r['end_date']}) - [{r['status']}]", r["id"])

    def load_employees(self):
        run_id = self.cmb_runs.currentData()
        if not run_id:
            self.table.setRowCount(0)
            return

        details = DatabaseManager.execute_query(
            """
            SELECT d.*, e.employee_number, e.full_name
            FROM payroll_details d
            JOIN employees e ON d.employee_id = e.id
            WHERE d.run_id = ?
            ORDER BY e.employee_number ASC
            """,
            (run_id,)
        )
        self.table.setRowCount(0)
        for d in details:
            row = self.table.rowCount()
            self.table.insertRow(row)

            self.table.setItem(row, 0, QTableWidgetItem(str(d["employee_id"])))
            self.table.setItem(row, 1, QTableWidgetItem(d["employee_number"]))
            self.table.setItem(row, 2, QTableWidgetItem(d["full_name"]))
            self.table.setItem(row, 3, QTableWidgetItem(format_currency(d["basic_salary"])))
            self.table.setItem(row, 4, QTableWidgetItem(format_currency(d["gross_earnings"])))
            self.table.setItem(row, 5, QTableWidgetItem(format_currency(d["total_employee_deductions"])))

            net_item = QTableWidgetItem(format_currency(d["net_salary"]))
            net_item.setForeground(Qt.darkGreen)
            self.table.setItem(row, 6, net_item)

            btn_gen = QPushButton("PDF Payslip")
            btn_gen.setObjectName("SecondaryBtn")
            emp_id = d["employee_id"]
            btn_gen.clicked.connect(lambda ch, eid=emp_id: self.generate_single_pdf(eid))
            self.table.setCellWidget(row, 7, btn_gen)

    def generate_single_pdf(self, emp_id: int):
        run_id = self.cmb_runs.currentData()
        if not run_id:
            return
        try:
            pdf_path = PdfReportService.generate_employee_payslip(run_id, emp_id)
            QMessageBox.information(self, "Payslip Generated", f"Individual payslip created:\n{pdf_path}")
        except Exception as e:
            QMessageBox.critical(self, "PDF Generation Error", str(e))

    def generate_bulk_pdf(self):
        run_id = self.cmb_runs.currentData()
        if not run_id:
            QMessageBox.warning(self, "Warning", "Please select a payroll run first.")
            return
        try:
            payslips = PdfReportService.generate_bulk_payslips(run_id)
            QMessageBox.information(self, "Bulk Generation Complete", f"Successfully generated {len(payslips)} individual PDF payslips in {PAYSLIPS_DIR}.")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def open_folder(self):
        PAYSLIPS_DIR.mkdir(parents=True, exist_ok=True)
        os.startfile(str(PAYSLIPS_DIR))
