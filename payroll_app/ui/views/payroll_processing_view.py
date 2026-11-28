"""
Payroll Processing Wizard View.
Executes the full 15-stage payroll workflow:
- Period selection
- Employee, Attendance, and Statutory verification
- Automated Calculation
- Approvals workflow
- Immutable snapshot Finalization & Locking
- Audited Reopening with reason
"""

from decimal import Decimal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QFrame,
    QGridLayout, QInputDialog, QDialog
)
from PySide6.QtCore import Qt
from ...core.config import format_currency
from ...database.connection import DatabaseManager
from ...services.payroll_service import PayrollService
from ...core.security import UserSession


class PayrollProcessingView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_run_id = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        # Header Title
        h_bar = QHBoxLayout()
        v_title = QVBoxLayout()
        lbl_title = QLabel("Payroll Processing Wizard")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: 700; color: #1B365D;")
        lbl_sub = QLabel("15-Stage calculation engine with statutory EPF/ETF compliance and immutable locking")
        lbl_sub.setStyleSheet("font-size: 12px; color: #64748B;")
        v_title.addWidget(lbl_title)
        v_title.addWidget(lbl_sub)
        h_bar.addLayout(v_title)
        h_bar.addStretch()

        self.btn_calculate = QPushButton("▶ Run Payroll Calculation")
        self.btn_calculate.setStyleSheet("background-color: #0D9488; font-size: 13px; padding: 8px 18px;")
        self.btn_calculate.clicked.connect(self.run_calculation)
        h_bar.addWidget(self.btn_calculate)

        self.btn_approve = QPushButton("✓ Approve Payroll")
        self.btn_approve.setStyleSheet("background-color: #2E75B6; font-size: 13px; padding: 8px 18px;")
        self.btn_approve.clicked.connect(self.approve_payroll)
        h_bar.addWidget(self.btn_approve)

        self.btn_finalize = QPushButton("🔒 Finalize & Lock Payroll")
        self.btn_finalize.setObjectName("SuccessBtn")
        self.btn_finalize.clicked.connect(self.finalize_payroll)
        h_bar.addWidget(self.btn_finalize)

        self.btn_reopen = QPushButton("🔓 Reopen Payroll")
        self.btn_reopen.setObjectName("DangerBtn")
        self.btn_reopen.clicked.connect(self.reopen_payroll)
        h_bar.addWidget(self.btn_reopen)

        layout.addLayout(h_bar)

        # Period Selector Bar
        p_bar = QHBoxLayout()
        p_bar.addWidget(QLabel("Select Payroll Period:"))
        self.cmb_periods = QComboBox()
        self.cmb_periods.currentIndexChanged.connect(self.load_selected_period)
        p_bar.addWidget(self.cmb_periods, 2)

        self.lbl_status_badge = QLabel("DRAFT")
        self.lbl_status_badge.setObjectName("BadgeWarning")
        self.lbl_status_badge.setAlignment(Qt.AlignCenter)
        p_bar.addWidget(self.lbl_status_badge)
        p_bar.addStretch()

        layout.addLayout(p_bar)

        # Financial Summary Cards
        self.grid_summary = QGridLayout()
        self.grid_summary.setSpacing(10)
        layout.addLayout(self.grid_summary)

        # Detailed Employee Payroll Table
        lbl_tbl = QLabel("Employee Salary Breakdown")
        lbl_tbl.setStyleSheet("font-size: 14px; font-weight: 700; color: #1B365D; margin-top: 6px;")
        layout.addWidget(lbl_tbl)

        self.table = QTableWidget()
        self.table.setColumnCount(13)
        self.table.setHorizontalHeaderLabels([
            "Emp No", "Full Name", "Basic Salary", "OT Amount", "Bonuses",
            "Allowances", "Gross Earnings", "EPF Emp (8%)", "Late / Deductions",
            "APIT Tax", "Total Deductions", "Net Salary", "Employer Cost"
        ])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        for col in [0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]:
            self.table.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeToContents)
        layout.addWidget(self.table)

        self.load_periods()

    def _create_summary_box(self, label: str, value: str, color: str = "#1B365D") -> QFrame:
        f = QFrame()
        f.setObjectName("KpiCard")
        f.setStyleSheet(f"#KpiCard {{ border-left: 3px solid {color}; padding: 8px 12px; }}")
        v = QVBoxLayout(f)
        v.setContentsMargins(8, 6, 8, 6)
        v.setSpacing(2)
        lbl_l = QLabel(label)
        lbl_l.setStyleSheet("font-size: 11px; font-weight: 600; color: #64748B;")
        lbl_v = QLabel(value)
        lbl_v.setStyleSheet(f"font-size: 15px; font-weight: 700; color: {color};")
        v.addWidget(lbl_l)
        v.addWidget(lbl_v)
        return f

    def load_periods(self):
        periods = PayrollService.get_payroll_periods()
        self.cmb_periods.clear()
        for p in periods:
            self.cmb_periods.addItem(f"{p['name']} ({p['start_date']} to {p['end_date']}) - [{p['status']}]", p["id"])

    def load_selected_period(self):
        period_id = self.cmb_periods.currentData()
        if not period_id:
            return

        run_rows = DatabaseManager.execute_query("SELECT * FROM payroll_runs WHERE period_id = ?", (period_id,))
        if not run_rows:
            self.current_run_id = None
            self.lbl_status_badge.setText("NOT CALCULATED")
            self.lbl_status_badge.setObjectName("BadgeWarning")
            self.table.setRowCount(0)
            self._render_summary_boxes(None)
            self._update_button_states("NotCalculated")
            return

        run = run_rows[0]
        self.current_run_id = run["id"]
        status = run["status"]
        self.lbl_status_badge.setText(status.upper())
        if status in ["Approved", "Finalized"]:
            self.lbl_status_badge.setObjectName("BadgeSuccess")
        elif status == "Reopened":
            self.lbl_status_badge.setObjectName("BadgeDanger")
        else:
            self.lbl_status_badge.setObjectName("BadgeWarning")

        self.lbl_status_badge.style().unpolish(self.lbl_status_badge)
        self.lbl_status_badge.style().polish(self.lbl_status_badge)

        self._render_summary_boxes(run)
        self._load_details_table(run["id"])
        self._update_button_states(status)

    def _update_button_states(self, status: str):
        is_locked = (status == "Finalized")
        self.btn_calculate.setEnabled(not is_locked)
        self.btn_approve.setEnabled(status in ["Calculated", "Reopened"])
        self.btn_finalize.setEnabled(status == "Approved")
        self.btn_reopen.setEnabled(is_locked)

    def _render_summary_boxes(self, run):
        while self.grid_summary.count():
            item = self.grid_summary.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not run:
            return

        self.grid_summary.addWidget(self._create_summary_box("Gross Earnings", format_currency(run["total_gross"]), "#1B365D"), 0, 0)
        self.grid_summary.addWidget(self._create_summary_box("Total Deductions", format_currency(run["total_employee_deductions"]), "#EF4444"), 0, 1)
        self.grid_summary.addWidget(self._create_summary_box("Net Salary Payable", format_currency(run["total_net"]), "#10B981"), 0, 2)
        self.grid_summary.addWidget(self._create_summary_box("EPF Employee (8%)", format_currency(run["total_epf_employee"]), "#2E75B6"), 0, 3)
        self.grid_summary.addWidget(self._create_summary_box("EPF Employer (12%)", format_currency(run["total_epf_employer"]), "#2E75B6"), 0, 4)
        self.grid_summary.addWidget(self._create_summary_box("ETF Employer (3%)", format_currency(run["total_etf_employer"]), "#0D9488"), 0, 5)
        self.grid_summary.addWidget(self._create_summary_box("Total Company Cost", format_currency(run["total_employer_cost"]), "#1B365D"), 0, 6)

    def _load_details_table(self, run_id: int):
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

            self.table.setItem(row, 0, QTableWidgetItem(d["employee_number"]))
            self.table.setItem(row, 1, QTableWidgetItem(d["full_name"]))
            self.table.setItem(row, 2, QTableWidgetItem(format_currency(d["basic_salary"])))
            self.table.setItem(row, 3, QTableWidgetItem(format_currency(d["ot_amount"])))
            self.table.setItem(row, 4, QTableWidgetItem(format_currency(d["attendance_bonus"] + d["other_bonuses"])))
            self.table.setItem(row, 5, QTableWidgetItem(format_currency(d["allowances"])))
            self.table.setItem(row, 6, QTableWidgetItem(format_currency(d["gross_earnings"])))
            self.table.setItem(row, 7, QTableWidgetItem(format_currency(d["epf_employee"])))

            other_ded = d["late_amount"] + d["loan_deduction"] + d["advance_deduction"] + d["no_pay_deduction"] + d["other_deductions"]
            self.table.setItem(row, 8, QTableWidgetItem(format_currency(other_ded)))
            self.table.setItem(row, 9, QTableWidgetItem(format_currency(d["apit_tax"])))
            self.table.setItem(row, 10, QTableWidgetItem(format_currency(d["total_employee_deductions"])))

            # Highlight net salary
            item_net = QTableWidgetItem(format_currency(d["net_salary"]))
            item_net.setForeground(Qt.darkGreen)
            self.table.setItem(row, 11, item_net)

            self.table.setItem(row, 12, QTableWidgetItem(format_currency(d["total_employer_cost"])))

    def run_calculation(self):
        period_id = self.cmb_periods.currentData()
        if not period_id:
            QMessageBox.warning(self, "No Period", "Please select a payroll period.")
            return

        try:
            run_id = PayrollService.calculate_payroll_run(period_id, "Administrator")
            QMessageBox.information(self, "Calculation Complete", "Payroll calculated successfully for all active employees.")
            self.load_selected_period()
        except Exception as e:
            QMessageBox.critical(self, "Calculation Error", str(e))

    def approve_payroll(self):
        if not self.current_run_id:
            return
        PayrollService.approve_payroll(self.current_run_id, "Administrator", "Payroll reviewed and verified.")
        QMessageBox.information(self, "Approved", "Payroll status updated to Approved.")
        self.load_selected_period()

    def finalize_payroll(self):
        if not self.current_run_id:
            return
        confirm = QMessageBox.question(
            self,
            "Confirm Finalization",
            "Finalizing payroll will lock this period, freeze records from modification, "
            "and automatically deduct loan instalments. Proceed?",
            QMessageBox.Yes | QMessageBox.No
        )
        if confirm == QMessageBox.Yes:
            PayrollService.finalize_payroll(self.current_run_id, "Administrator")
            QMessageBox.information(self, "Finalized", "Payroll run finalized and permanently locked.")
            self.load_selected_period()

    def reopen_payroll(self):
        if not self.current_run_id:
            return
        reason, ok = QInputDialog.getText(
            self,
            "Reopen Payroll Authorization",
            "Enter the mandatory reason for unlocking this finalized payroll:"
        )
        if ok and reason.strip():
            PayrollService.reopen_payroll(self.current_run_id, "Administrator", reason.strip())
            QMessageBox.information(self, "Reopened", "Payroll unlocked. All modifications will be logged in the audit trail.")
            self.load_selected_period()
