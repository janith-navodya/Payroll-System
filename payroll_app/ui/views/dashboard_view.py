"""
Dashboard View.
Displays all enterprise KPIs, financial metrics, and operational alerts.
"""

from decimal import Decimal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton,
    QFrame, QScrollArea, QTableWidget, QTableWidgetItem, QHeaderView
)
from PySide6.QtCore import Qt, Signal
from ...core.config import format_currency
from ...database.connection import DatabaseManager


class DashboardView(QWidget):
    navigate_to_page = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(16)

        # Scroll Area for responsive display
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        container = QWidget()
        self.content_layout = QVBoxLayout(container)
        self.content_layout.setSpacing(16)

        # Header Title Area
        header_box = QHBoxLayout()
        v_title = QVBoxLayout()
        lbl_title = QLabel("Executive Dashboard")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: 700; color: #1B365D;")
        lbl_sub = QLabel("Sri Lankan Payroll, HR & Statutory Contributions Overview")
        lbl_sub.setStyleSheet("font-size: 12px; color: #64748B;")
        v_title.addWidget(lbl_title)
        v_title.addWidget(lbl_sub)
        header_box.addLayout(v_title)
        header_box.addStretch()

        btn_refresh = QPushButton("↻ Refresh Dashboard")
        btn_refresh.setObjectName("SecondaryBtn")
        btn_refresh.clicked.connect(self.refresh_data)
        header_box.addWidget(btn_refresh)

        self.content_layout.addLayout(header_box)

        # 1. Primary Employee Stat Cards Grid
        self.grid_kpis = QGridLayout()
        self.grid_kpis.setSpacing(12)
        self.content_layout.addLayout(self.grid_kpis)

        # 2. Financial & Payroll Summary Grid
        lbl_fin = QLabel("Latest Payroll Financial Metrics")
        lbl_fin.setStyleSheet("font-size: 15px; font-weight: 700; color: #1B365D; margin-top: 10px;")
        self.content_layout.addWidget(lbl_fin)

        self.grid_financials = QGridLayout()
        self.grid_financials.setSpacing(12)
        self.content_layout.addLayout(self.grid_financials)

        # 3. Operational Alerts Section
        lbl_alerts = QLabel("Operational Alerts & Compliance Deadlines")
        lbl_alerts.setStyleSheet("font-size: 15px; font-weight: 700; color: #1B365D; margin-top: 10px;")
        self.content_layout.addWidget(lbl_alerts)

        self.alerts_table = QTableWidget()
        self.alerts_table.setColumnCount(4)
        self.alerts_table.setHorizontalHeaderLabels(["Severity", "Alert Category", "Description", "Action Required"])
        self.alerts_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.alerts_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.alerts_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.alerts_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.alerts_table.setMinimumHeight(180)
        self.content_layout.addWidget(self.alerts_table)

        scroll.setWidget(container)
        main_layout.addWidget(scroll)

        self.refresh_data()

    def _create_kpi_card(self, label: str, value: str, color_accent: str = "#1B365D") -> QFrame:
        card = QFrame()
        card.setObjectName("KpiCard")
        card.setStyleSheet(f"#KpiCard {{ border-left: 4px solid {color_accent}; }}")
        v = QVBoxLayout(card)
        v.setContentsMargins(14, 12, 14, 12)
        v.setSpacing(4)

        lbl_l = QLabel(label)
        lbl_l.setObjectName("KpiLabel")
        lbl_v = QLabel(value)
        lbl_v.setObjectName("KpiValue")
        lbl_v.setStyleSheet(f"color: {color_accent};")

        v.addWidget(lbl_l)
        v.addWidget(lbl_v)
        return card

    def refresh_data(self):
        """Query DB and update dashboard statistics."""
        # 1. Employee Counts
        emp_counts = DatabaseManager.execute_query(
            """
            SELECT
                COUNT(*) as total,
                COUNT(CASE WHEN employment_status = 'Active' THEN 1 END) as active,
                COUNT(CASE WHEN employment_status != 'Active' THEN 1 END) as inactive,
                COUNT(CASE WHEN epf_member_number IS NULL OR epf_member_number = '' THEN 1 END) as missing_epf
            FROM employees
            """
        )[0]

        # Clear existing KPI cards
        while self.grid_kpis.count():
            item = self.grid_kpis.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        self.grid_kpis.addWidget(self._create_kpi_card("Total Employees", str(emp_counts["total"]), "#1B365D"), 0, 0)
        self.grid_kpis.addWidget(self._create_kpi_card("Active Workforce", str(emp_counts["active"]), "#10B981"), 0, 1)
        self.grid_kpis.addWidget(self._create_kpi_card("Inactive / Terminated", str(emp_counts["inactive"]), "#64748B"), 0, 2)

        # Current Period
        cur_period = DatabaseManager.execute_query("SELECT * FROM payroll_periods ORDER BY id DESC LIMIT 1")
        period_name = cur_period[0]["name"] if cur_period else "No Period Created"
        self.grid_kpis.addWidget(self._create_kpi_card("Active Payroll Period", period_name, "#2E75B6"), 0, 3)

        # 2. Latest Payroll Financials
        latest_run = DatabaseManager.execute_query("SELECT * FROM payroll_runs ORDER BY id DESC LIMIT 1")
        while self.grid_financials.count():
            item = self.grid_financials.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if latest_run:
            r = latest_run[0]
            self.grid_financials.addWidget(self._create_kpi_card("Total Basic Salary", format_currency(r["total_basic"]), "#1B365D"), 0, 0)
            self.grid_financials.addWidget(self._create_kpi_card("Total Overtime Amount", format_currency(r["total_ot"]), "#0D9488"), 0, 1)
            self.grid_financials.addWidget(self._create_kpi_card("Total Late Deductions", format_currency(r["total_late_deductions"]), "#EF4444"), 0, 2)
            self.grid_financials.addWidget(self._create_kpi_card("Total Bonuses & Allowances", format_currency(r["total_bonuses"] + r["total_allowances"]), "#2E75B6"), 0, 3)

            self.grid_financials.addWidget(self._create_kpi_card("Total Employee Deductions", format_currency(r["total_employee_deductions"]), "#F59E0B"), 1, 0)
            self.grid_financials.addWidget(self._create_kpi_card("Total Net Salary Payable", format_currency(r["total_net"]), "#10B981"), 1, 1)
            self.grid_financials.addWidget(self._create_kpi_card("EPF Employee (8%)", format_currency(r["total_epf_employee"]), "#1B365D"), 1, 2)
            self.grid_financials.addWidget(self._create_kpi_card("EPF Employer (12%)", format_currency(r["total_epf_employer"]), "#1B365D"), 1, 3)

            self.grid_financials.addWidget(self._create_kpi_card("ETF Employer (3%)", format_currency(r["total_etf_employer"]), "#0D9488"), 2, 0)
            self.grid_financials.addWidget(self._create_kpi_card("Total Employer Statutory Cost", format_currency(r["total_employer_statutory"]), "#2E75B6"), 2, 1)
            self.grid_financials.addWidget(self._create_kpi_card("Total Company Payroll Cost", format_currency(r["total_employer_cost"]), "#1B365D"), 2, 2)
            self.grid_financials.addWidget(self._create_kpi_card("Payroll Status", r["status"].upper(), "#10B981" if r["is_locked"] else "#F59E0B"), 2, 3)
        else:
            self.grid_financials.addWidget(self._create_kpi_card("Payroll Run", "No Run Computed Yet", "#64748B"), 0, 0)

        # 3. Operational Alerts
        self.alerts_table.setRowCount(0)
        alerts = []

        # Check missing EPF numbers
        if emp_counts["missing_epf"] > 0:
            alerts.append(("WARNING", "Statutory Compliance", f"{emp_counts['missing_epf']} employee(s) missing EPF member numbers", "Update EPF numbers in Employee Management"))

        # Check pending leave approvals
        pending_leaves = DatabaseManager.execute_query("SELECT COUNT(*) as c FROM leave_applications WHERE status = 'Pending'")[0]["c"]
        if pending_leaves > 0:
            alerts.append(("INFO", "Leave Management", f"{pending_leaves} pending leave application(s) awaiting approval", "Review and approve in Leave Management"))

        # Check outstanding employee loans
        active_loans = DatabaseManager.execute_query("SELECT COUNT(*) as c, SUM(outstanding_balance) as b FROM employee_loans WHERE status = 'Active'")[0]
        if active_loans["c"] > 0:
            alerts.append(("INFO", "Loan Management", f"{active_loans['c']} active loans outstanding ({format_currency(active_loans['b'])})", "Auto-deductions active on payroll runs"))

        # Check unpaid bank salaries
        unpaid_salaries = DatabaseManager.execute_query("SELECT COUNT(*) as c FROM bank_payments WHERE payment_status = 'Unpaid'")[0]["c"]
        if unpaid_salaries > 0:
            alerts.append(("CRITICAL", "Bank Payment", f"{unpaid_salaries} finalized salaries pending bank disbursement", "Export bank schedule and disburse"))

        # Check employees approaching 5-year gratuity milestone
        gratuity_milestones = DatabaseManager.execute_query(
            """
            SELECT COUNT(*) as c FROM employees
            WHERE employment_status = 'Active'
              AND (julianday('now') - julianday(date_joined)) >= (5 * 365.25)
            """
        )[0]["c"]
        if gratuity_milestones > 0:
            alerts.append(("INFO", "Statutory Gratuity", f"{gratuity_milestones} active employee(s) eligible for statutory gratuity (>= 5 years service)", "Payment of Gratuity Act No. 12 of 1983 applicable"))

        # Statutory deadline (EPF/ETF due by last working day of subsequent month)
        alerts.append(("IMPORTANT", "Statutory Remittance", "EPF & ETF monthly returns must be remitted before the final working day of each calendar month", "Generate Sheet 7 & 8 in Reports"))

        for sev, cat, desc, act in alerts:
            row = self.alerts_table.rowCount()
            self.alerts_table.insertRow(row)

            lbl_sev = QLabel(sev)
            if sev in ["CRITICAL", "DANGER"]:
                lbl_sev.setObjectName("BadgeDanger")
            elif sev in ["WARNING", "IMPORTANT"]:
                lbl_sev.setObjectName("BadgeWarning")
            else:
                lbl_sev.setObjectName("BadgeSuccess")
            lbl_sev.setAlignment(Qt.AlignCenter)

            self.alerts_table.setCellWidget(row, 0, lbl_sev)
            self.alerts_table.setItem(row, 1, QTableWidgetItem(cat))
            self.alerts_table.setItem(row, 2, QTableWidgetItem(desc))
            self.alerts_table.setItem(row, 3, QTableWidgetItem(act))
