"""
Bank Payment Management View.
Manages salary payment schedules, bulk bank transfer file export (SLIPS / CEFT format),
and payment status reconciliation.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QFileDialog
)
from PySide6.QtCore import Qt
from ...core.config import format_currency
from ...database.connection import DatabaseManager
from ...services.bank_payment_service import BankPaymentService


class BankPaymentsView(QWidget):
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
        lbl_title = QLabel("Bank Payment Management")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: 700; color: #1B365D;")
        lbl_sub = QLabel("Bank disbursement schedule, automated SLIPS / CEFT bulk export and payment tracking")
        lbl_sub.setStyleSheet("font-size: 12px; color: #64748B;")
        v_title.addWidget(lbl_title)
        v_title.addWidget(lbl_sub)
        h_bar.addLayout(v_title)
        h_bar.addStretch()

        btn_export = QPushButton("Export Bank Payment File (CSV / SLIPS)")
        btn_export.setStyleSheet("background-color: #0D9488; font-size: 13px; padding: 8px 18px;")
        btn_export.clicked.connect(self.export_bank_file)
        h_bar.addWidget(btn_export)

        layout.addLayout(h_bar)

        # Period Filter
        f_bar = QHBoxLayout()
        f_bar.addWidget(QLabel("Select Finalized Payroll Run:"))
        self.cmb_runs = QComboBox()
        self.cmb_runs.currentIndexChanged.connect(self.load_schedule)
        f_bar.addWidget(self.cmb_runs, 2)
        f_bar.addStretch()

        btn_mark_paid = QPushButton("Mark All as Paid")
        btn_mark_paid.setObjectName("SuccessBtn")
        btn_mark_paid.clicked.connect(self.mark_all_paid)
        f_bar.addWidget(btn_mark_paid)

        layout.addLayout(f_bar)

        # Payment Table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "Payment ID", "Emp No", "Beneficiary Name", "Bank Name",
            "Branch", "Account Number", "Net Salary (LKR)", "Status"
        ])
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        for col in [0, 1, 3, 4, 5, 6, 7]:
            self.table.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeToContents)
        layout.addWidget(self.table)

        self.load_runs()

    def load_runs(self):
        runs = DatabaseManager.execute_query(
            """
            SELECT r.*, p.name as period_name
            FROM payroll_runs r
            JOIN payroll_periods p ON r.period_id = p.id
            ORDER BY r.id DESC
            """
        )
        self.cmb_runs.clear()
        for r in runs:
            self.cmb_runs.addItem(f"Run #{r['id']} - {r['period_name']} ({r['status']})", r["id"])

    def load_schedule(self):
        run_id = self.cmb_runs.currentData()
        if not run_id:
            self.table.setRowCount(0)
            return

        payments = BankPaymentService.get_payment_schedule(run_id)
        self.table.setRowCount(0)
        for p in payments:
            row = self.table.rowCount()
            self.table.insertRow(row)

            self.table.setItem(row, 0, QTableWidgetItem(str(p["id"])))
            self.table.setItem(row, 1, QTableWidgetItem(p["employee_number"]))
            self.table.setItem(row, 2, QTableWidgetItem(p.get("account_holder") or p["full_name"]))
            self.table.setItem(row, 3, QTableWidgetItem(p.get("bank_name") or "-"))
            self.table.setItem(row, 4, QTableWidgetItem(p.get("bank_branch") or "-"))
            self.table.setItem(row, 5, QTableWidgetItem(p.get("account_number") or "-"))

            sal_item = QTableWidgetItem(format_currency(p["net_salary"]))
            sal_item.setForeground(Qt.darkGreen)
            self.table.setItem(row, 6, sal_item)

            lbl_st = QLabel(p["payment_status"])
            lbl_st.setAlignment(Qt.AlignCenter)
            lbl_st.setObjectName("BadgeSuccess" if p["payment_status"] == "Paid" else "BadgeWarning")
            self.table.setCellWidget(row, 7, lbl_st)

    def export_bank_file(self):
        run_id = self.cmb_runs.currentData()
        if not run_id:
            QMessageBox.warning(self, "Warning", "Please select a payroll run.")
            return

        path, _ = QFileDialog.getSaveFileName(self, "Export Bank File", f"Bank_Payment_Run_{run_id}.csv", "CSV Files (*.csv)")
        if not path:
            return

        csv_content = BankPaymentService.generate_bank_csv(run_id)
        with open(path, "w", encoding="utf-8") as f:
            f.write(csv_content)

        QMessageBox.information(self, "Export Successful", f"Generated bank schedule file:\n{path}")

    def mark_all_paid(self):
        run_id = self.cmb_runs.currentData()
        if not run_id:
            return
        payments = BankPaymentService.get_payment_schedule(run_id)
        for p in payments:
            BankPaymentService.mark_payment_status(p["id"], "Paid", f"BATCH-{run_id}")
        QMessageBox.information(self, "Status Updated", "All bank payments marked as Paid.")
        self.load_schedule()
