"""
Employee History and Audit Trail View.
Preserves lifetime employment history, salary changes, leave logs, and system audit trails.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QTabWidget
)
from PySide6.QtCore import Qt
from ...core.config import format_currency
from ...database.connection import DatabaseManager


class EmployeeHistoryView(QWidget):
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
        lbl_title = QLabel("Employee History & Audit Trail")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: 700; color: #1B365D;")
        lbl_sub = QLabel("Historical payroll records, attendance archives, and enterprise security audit logs")
        lbl_sub.setStyleSheet("font-size: 12px; color: #64748B;")
        v_title.addWidget(lbl_title)
        v_title.addWidget(lbl_sub)
        h_bar.addLayout(v_title)
        h_bar.addStretch()

        btn_refresh = QPushButton("↻ Refresh Records")
        btn_refresh.setObjectName("SecondaryBtn")
        btn_refresh.clicked.connect(self.load_data)
        h_bar.addWidget(btn_refresh)

        layout.addLayout(h_bar)

        self.tabs = QTabWidget()

        # Tab 1: Historical Payroll Details
        t1 = QWidget()
        v1 = QVBoxLayout(t1)
        self.table_salary_history = QTableWidget()
        self.table_salary_history.setColumnCount(8)
        self.table_salary_history.setHorizontalHeaderLabels([
            "Period", "Emp No", "Full Name", "Basic Salary",
            "OT Amount", "Total Deductions", "Net Salary", "Finalized Date"
        ])
        self.table_salary_history.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        for col in [0, 1, 3, 4, 5, 6, 7]:
            self.table_salary_history.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeToContents)
        v1.addWidget(self.table_salary_history)
        self.tabs.addTab(t1, "1. Salary & Payroll History")

        # Tab 2: System Audit Trail
        t2 = QWidget()
        v2 = QVBoxLayout(t2)
        self.table_audit = QTableWidget()
        self.table_audit.setColumnCount(7)
        self.table_audit.setHorizontalHeaderLabels([
            "ID", "User", "Action", "Target",
            "Record ID", "Reason / Notes", "Timestamp"
        ])
        self.table_audit.horizontalHeader().setSectionResizeMode(5, QHeaderView.Stretch)
        for col in [0, 1, 2, 3, 4, 6]:
            self.table_audit.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeToContents)
        v2.addWidget(self.table_audit)
        self.tabs.addTab(t2, "2. System Audit Trail")

        layout.addWidget(self.tabs)
        self.load_data()

    def load_data(self):
        # 1. Salary History
        salaries = DatabaseManager.execute_query(
            """
            SELECT d.*, e.employee_number, e.full_name, p.name as period_name, r.finalized_at
            FROM payroll_details d
            JOIN employees e ON d.employee_id = e.id
            JOIN payroll_runs r ON d.run_id = r.id
            JOIN payroll_periods p ON r.period_id = p.id
            ORDER BY r.id DESC, e.employee_number ASC
            LIMIT 200
            """
        )
        self.table_salary_history.setRowCount(0)
        for s in salaries:
            row = self.table_salary_history.rowCount()
            self.table_salary_history.insertRow(row)

            self.table_salary_history.setItem(row, 0, QTableWidgetItem(s["period_name"]))
            self.table_salary_history.setItem(row, 1, QTableWidgetItem(s["employee_number"]))
            self.table_salary_history.setItem(row, 2, QTableWidgetItem(s["full_name"]))
            self.table_salary_history.setItem(row, 3, QTableWidgetItem(format_currency(s["basic_salary"])))
            self.table_salary_history.setItem(row, 4, QTableWidgetItem(format_currency(s["ot_amount"])))
            self.table_salary_history.setItem(row, 5, QTableWidgetItem(format_currency(s["total_employee_deductions"])))

            net_item = QTableWidgetItem(format_currency(s["net_salary"]))
            net_item.setForeground(Qt.darkGreen)
            self.table_salary_history.setItem(row, 6, net_item)

            self.table_salary_history.setItem(row, 7, QTableWidgetItem(str(s["finalized_at"] or "Pending")))

        # 2. Audit Trail
        audits = DatabaseManager.execute_query(
            "SELECT * FROM audit_logs ORDER BY id DESC LIMIT 200"
        )
        self.table_audit.setRowCount(0)
        for a in audits:
            row = self.table_audit.rowCount()
            self.table_audit.insertRow(row)

            self.table_audit.setItem(row, 0, QTableWidgetItem(str(a["id"])))
            self.table_audit.setItem(row, 1, QTableWidgetItem(a["user_name"]))
            self.table_audit.setItem(row, 2, QTableWidgetItem(a["action"]))
            self.table_audit.setItem(row, 3, QTableWidgetItem(a["record_type"]))
            self.table_audit.setItem(row, 4, QTableWidgetItem(str(a.get("record_id") or "-")))
            self.table_audit.setItem(row, 5, QTableWidgetItem(a.get("reason") or "-"))
            self.table_audit.setItem(row, 6, QTableWidgetItem(str(a["created_at"])))
