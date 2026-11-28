"""
EPF and ETF Statutory Management View.
Strictly conforms to Sri Lankan Labour Laws:
- EPF Employee Contribution: 8% (Deducted from salary)
- EPF Employer Contribution: 12% (Paid by company)
- ETF Employer Contribution: 3% (Paid by company, 0% employee deduction)
- Total EPF 20%
- Calendar-Month statutory allocation
- R1/R4 remittance schedule tracking
"""

from decimal import Decimal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QFrame, QGridLayout, QMessageBox
)
from PySide6.QtCore import Qt
from ...core.config import format_currency
from ...database.connection import DatabaseManager
from ...engines.statutory_engine import StatutoryEngine


class EpfEtfView(QWidget):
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
        lbl_title = QLabel("Sri Lankan EPF & ETF Statutory Management")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: 700; color: #1B365D;")
        lbl_sub = QLabel("Employees' Provident Fund (8% / 12%) and Employees' Trust Fund (3% Employer) statutory compliance")
        lbl_sub.setStyleSheet("font-size: 12px; color: #64748B;")
        v_title.addWidget(lbl_title)
        v_title.addWidget(lbl_sub)
        h_bar.addLayout(v_title)
        h_bar.addStretch()

        btn_refresh = QPushButton("↻ Refresh Statutory Summary")
        btn_refresh.setObjectName("SecondaryBtn")
        btn_refresh.clicked.connect(self.load_data)
        h_bar.addWidget(btn_refresh)

        layout.addLayout(h_bar)

        # Statutory Rates Cards
        grid = QGridLayout()
        grid.setSpacing(12)

        def make_rate_card(title: str, rate: str, treatment: str, color: str):
            f = QFrame()
            f.setObjectName("KpiCard")
            f.setStyleSheet(f"#KpiCard {{ border-left: 4px solid {color}; }}")
            v = QVBoxLayout(f)
            v.setContentsMargins(14, 12, 14, 12)
            lbl_t = QLabel(title)
            lbl_t.setStyleSheet("font-size: 11.5px; font-weight: 600; color: #64748B;")
            lbl_r = QLabel(rate)
            lbl_r.setStyleSheet(f"font-size: 22px; font-weight: 700; color: {color};")
            lbl_tr = QLabel(treatment)
            lbl_tr.setStyleSheet("font-size: 11px; color: #475569;")
            v.addWidget(lbl_t)
            v.addWidget(lbl_r)
            v.addWidget(lbl_tr)
            return f

        grid.addWidget(make_rate_card("EPF Employee Contribution", "8.0%", "Deducted from Employee Net Salary", "#1B365D"), 0, 0)
        grid.addWidget(make_rate_card("EPF Employer Contribution", "12.0%", "Company Expense (Not Deducted)", "#2E75B6"), 0, 1)
        grid.addWidget(make_rate_card("Total Combined EPF", "20.0%", "Total Remitted to Central Bank", "#1B365D"), 0, 2)
        grid.addWidget(make_rate_card("ETF Employer Contribution", "3.0%", "Company Expense (Employee Deduction: 0%)", "#0D9488"), 0, 3)
        layout.addLayout(grid)

        # Active Employee Statutory Schedule Table
        lbl_tbl = QLabel("Employee Statutory Contribution Schedule (Current Payroll)")
        lbl_tbl.setStyleSheet("font-size: 14px; font-weight: 700; color: #1B365D; margin-top: 8px;")
        layout.addWidget(lbl_tbl)

        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "EPF No", "ETF No", "NIC", "Employee Name",
            "EPF Applicable Base", "EPF Employee (8%)", "EPF Employer (12%)", "ETF Employer (3%)"
        ])
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        for col in [0, 1, 2, 4, 5, 6, 7]:
            self.table.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeToContents)
        layout.addWidget(self.table)

        self.load_data()

    def load_data(self):
        latest_run = DatabaseManager.execute_query("SELECT id FROM payroll_runs ORDER BY id DESC LIMIT 1")
        if not latest_run:
            self.table.setRowCount(0)
            return

        run_id = latest_run[0]["id"]
        details = DatabaseManager.execute_query(
            """
            SELECT d.*, e.employee_number, e.full_name, e.nic_number, e.epf_member_number, e.etf_member_number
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

            self.table.setItem(row, 0, QTableWidgetItem(d["epf_member_number"] or "-"))
            self.table.setItem(row, 1, QTableWidgetItem(d["etf_member_number"] or d["epf_member_number"] or "-"))
            self.table.setItem(row, 2, QTableWidgetItem(d["nic_number"]))
            self.table.setItem(row, 3, QTableWidgetItem(d["full_name"]))
            self.table.setItem(row, 4, QTableWidgetItem(format_currency(d["epf_base"])))

            emp_item = QTableWidgetItem(format_currency(d["epf_employee"]))
            emp_item.setForeground(Qt.red)
            self.table.setItem(row, 5, emp_item)

            self.table.setItem(row, 6, QTableWidgetItem(format_currency(d["epf_employer"])))
            self.table.setItem(row, 7, QTableWidgetItem(format_currency(d["etf_employer"])))
