"""
Loans and Advances Management View.
Manage employee loans, salary advances, automated instalment deductions,
repayment histories, and balance tracking.
"""

from decimal import Decimal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QMessageBox, QDialog, QFormLayout,
    QLineEdit, QComboBox, QDoubleSpinBox, QSpinBox, QDateEdit
)
from PySide6.QtCore import Qt, QDate
from ...core.config import format_currency
from ...database.connection import DatabaseManager
from ...services.loan_service import LoanService


class LoanDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Issue Loan or Salary Advance")
        self.resize(440, 340)
        self.init_ui()

    def init_ui(self):
        v = QVBoxLayout(self)
        f = QFormLayout()

        self.cmb_emp = QComboBox()
        emps = DatabaseManager.execute_query("SELECT id, employee_number, full_name FROM employees WHERE employment_status = 'Active'")
        for e in emps:
            self.cmb_emp.addItem(f"{e['employee_number']} - {e['full_name']}", e["id"])

        self.cmb_type = QComboBox()
        self.cmb_type.addItems(["Loan", "Salary Advance"])

        self.txt_ref = QLineEdit(f"LN-{QDate.currentDate().toString('yyyyMMdd')}-01")
        self.dt_date = QDateEdit(calendarPopup=True)
        self.dt_date.setDate(QDate.currentDate())

        self.spn_amount = QDoubleSpinBox()
        self.spn_amount.setMaximum(99999999.00)
        self.spn_amount.setValue(50000.00)
        self.spn_amount.setPrefix("Rs. ")

        self.spn_instalments = QSpinBox()
        self.spn_instalments.setValue(10)
        self.spn_instalments.valueChanged.connect(self.update_monthly)

        self.spn_monthly = QDoubleSpinBox()
        self.spn_monthly.setMaximum(99999999.00)
        self.spn_monthly.setValue(5000.00)
        self.spn_monthly.setPrefix("Rs. ")

        self.spn_amount.valueChanged.connect(self.update_monthly)

        f.addRow("Employee *:", self.cmb_emp)
        f.addRow("Facility Type:", self.cmb_type)
        f.addRow("Loan Reference *:", self.txt_ref)
        f.addRow("Disbursement Date:", self.dt_date)
        f.addRow("Principal Amount (LKR) *:", self.spn_amount)
        f.addRow("Number of Instalments *:", self.spn_instalments)
        f.addRow("Monthly Instalment (LKR) *:", self.spn_monthly)
        v.addLayout(f)

        h = QHBoxLayout()
        h.addStretch()
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setObjectName("SecondaryBtn")
        btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("Issue Facility")
        btn_save.clicked.connect(self.save)
        h.addWidget(btn_cancel)
        h.addWidget(btn_save)
        v.addLayout(h)

    def update_monthly(self):
        amt = self.spn_amount.value()
        n = max(1, self.spn_instalments.value())
        self.spn_monthly.setValue(round(amt / n, 2))

    def save(self):
        LoanService.issue_loan(
            employee_id=self.cmb_emp.currentData(),
            loan_type=self.cmb_type.currentText(),
            loan_reference=self.txt_ref.text().strip(),
            loan_date=self.dt_date.date().toPython(),
            amount=Decimal(str(self.spn_amount.value())),
            monthly_instalment=Decimal(str(self.spn_monthly.value())),
            number_of_instalments=self.spn_instalments.value()
        )
        QMessageBox.information(self, "Success", "Loan/Advance facility issued successfully.")
        self.accept()


class LoansAdvancesView(QWidget):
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
        lbl_title = QLabel("Loans & Advances Management")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: 700; color: #1B365D;")
        lbl_sub = QLabel("Automated monthly instalment deductions, balance caps, and repayment scheduling")
        lbl_sub.setStyleSheet("font-size: 12px; color: #64748B;")
        v_title.addWidget(lbl_title)
        v_title.addWidget(lbl_sub)
        h_bar.addLayout(v_title)
        h_bar.addStretch()

        btn_issue = QPushButton("+ Issue Loan / Advance")
        btn_issue.clicked.connect(self.issue_loan)
        h_bar.addWidget(btn_issue)

        layout.addLayout(h_bar)

        # Loans Table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "Ref No", "Emp No", "Employee Name", "Type",
            "Principal", "Instalment", "Outstanding Balance", "Status"
        ])
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        for col in [0, 1, 3, 4, 5, 6, 7]:
            self.table.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeToContents)
        layout.addWidget(self.table)

        self.load_loans()

    def load_loans(self):
        loans = LoanService.get_employee_loans(status="All")
        self.table.setRowCount(0)
        for l in loans:
            row = self.table.rowCount()
            self.table.insertRow(row)

            self.table.setItem(row, 0, QTableWidgetItem(l["loan_reference"]))
            self.table.setItem(row, 1, QTableWidgetItem(l["employee_number"]))
            self.table.setItem(row, 2, QTableWidgetItem(l["full_name"]))
            self.table.setItem(row, 3, QTableWidgetItem(l["loan_type"]))
            self.table.setItem(row, 4, QTableWidgetItem(format_currency(l["original_amount"])))
            self.table.setItem(row, 5, QTableWidgetItem(format_currency(l["monthly_instalment"])))

            bal_item = QTableWidgetItem(format_currency(l["outstanding_balance"]))
            if l["outstanding_balance"] > 0:
                bal_item.setForeground(Qt.red)
            self.table.setItem(row, 6, bal_item)

            lbl_st = QLabel(l["status"])
            lbl_st.setAlignment(Qt.AlignCenter)
            lbl_st.setObjectName("BadgeSuccess" if l["status"] == "Completed" else "BadgeWarning")
            self.table.setCellWidget(row, 7, lbl_st)

    def issue_loan(self):
        dlg = LoanDialog(parent=self)
        if dlg.exec() == QDialog.Accepted:
            self.load_loans()
