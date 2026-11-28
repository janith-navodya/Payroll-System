"""
Gratuity and Final Settlement View.
Implements Sri Lankan Payment of Gratuity Act No. 12 of 1983:
- Service duration verification (>= 5 years continuous service requirement)
- Calculation: Half month's last drawn basic per year of service
- Settlement statement with unpaid salary, leave encashment, and loan balance deductions
"""

from decimal import Decimal
from datetime import date
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QFrame,
    QFormLayout, QDateEdit, QDoubleSpinBox, QLineEdit, QDialog
)
from PySide6.QtCore import Qt, QDate
from ...core.config import format_currency
from ...database.connection import DatabaseManager
from ...engines.gratuity_engine import GratuityEngine


class FinalSettlementDialog(QDialog):
    """Compute and record employee final separation & statutory gratuity."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Calculate Employee Final Settlement & Gratuity")
        self.resize(600, 480)
        self.init_ui()

    def init_ui(self):
        v = QVBoxLayout(self)
        f = QFormLayout()

        self.cmb_emp = QComboBox()
        self.load_employees()
        self.cmb_emp.currentIndexChanged.connect(self.on_employee_change)

        self.dt_joined = QDateEdit()
        self.dt_joined.setReadOnly(True)
        self.dt_resigned = QDateEdit(calendarPopup=True)
        self.dt_resigned.setDate(QDate.currentDate())
        self.dt_resigned.dateChanged.connect(self.recompute)

        self.cmb_reason = QComboBox()
        self.cmb_reason.addItems(["Resignation", "Retirement", "Termination", "Contract End", "Mutual Agreement"])

        self.spn_basic = QDoubleSpinBox()
        self.spn_basic.setMaximum(99999999.00)
        self.spn_basic.setPrefix("Rs. ")
        self.spn_basic.valueChanged.connect(self.recompute)

        self.lbl_eligibility = QLabel("Checking eligibility...")
        self.lbl_gratuity = QLabel("Rs. 0.00")
        self.lbl_gratuity.setStyleSheet("font-size: 14px; font-weight: 700; color: #1B365D;")

        self.spn_unpaid_sal = QDoubleSpinBox()
        self.spn_unpaid_sal.setMaximum(99999999.00)
        self.spn_unpaid_sal.setPrefix("Rs. ")
        self.spn_unpaid_sal.valueChanged.connect(self.update_total_settlement)

        self.spn_leave_encash = QDoubleSpinBox()
        self.spn_leave_encash.setMaximum(99999999.00)
        self.spn_leave_encash.setPrefix("Rs. ")
        self.spn_leave_encash.valueChanged.connect(self.update_total_settlement)

        self.spn_loan_deduct = QDoubleSpinBox()
        self.spn_loan_deduct.setMaximum(99999999.00)
        self.spn_loan_deduct.setPrefix("Rs. ")
        self.spn_loan_deduct.valueChanged.connect(self.update_total_settlement)

        self.lbl_net_settlement = QLabel("Rs. 0.00")
        self.lbl_net_settlement.setStyleSheet("font-size: 16px; font-weight: 700; color: #10B981;")

        f.addRow("Employee *:", self.cmb_emp)
        f.addRow("Date Joined:", self.dt_joined)
        f.addRow("Separation Date *:", self.dt_resigned)
        f.addRow("Reason for Leaving:", self.cmb_reason)
        f.addRow("Last Drawn Basic Salary:", self.spn_basic)
        f.addRow("Gratuity Eligibility (>=5 Yrs):", self.lbl_eligibility)
        f.addRow("Statutory Gratuity Amount:", self.lbl_gratuity)
        f.addRow("Unpaid Salary Payable:", self.spn_unpaid_sal)
        f.addRow("Leave Encashment:", self.spn_leave_encash)
        f.addRow("Outstanding Loan Deductions:", self.spn_loan_deduct)
        f.addRow("Net Final Settlement Amount:", self.lbl_net_settlement)

        v.addLayout(f)

        h = QHBoxLayout()
        h.addStretch()
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setObjectName("SecondaryBtn")
        btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("Save Final Settlement")
        btn_save.clicked.connect(self.save)
        h.addWidget(btn_cancel)
        h.addWidget(btn_save)
        v.addLayout(h)

        self.on_employee_change()

    def load_employees(self):
        emps = DatabaseManager.execute_query("SELECT id, employee_number, full_name, date_joined, basic_salary FROM employees")
        for e in emps:
            self.cmb_emp.addItem(f"{e['employee_number']} - {e['full_name']}", e)

    def on_employee_change(self):
        emp_data = self.cmb_emp.currentData()
        if not emp_data:
            return
        dj = QDate.fromString(emp_data["date_joined"], "yyyy-MM-dd")
        self.dt_joined.setDate(dj)
        self.spn_basic.setValue(float(emp_data["basic_salary"]))

        # Check existing loans
        emp_id = emp_data["id"]
        loans = DatabaseManager.execute_query("SELECT SUM(outstanding_balance) as bal FROM employee_loans WHERE employee_id = ? AND status = 'Active'", (emp_id,))
        loan_bal = float(loans[0]["bal"] or 0.0)
        self.spn_loan_deduct.setValue(loan_bal)

        self.recompute()

    def recompute(self):
        emp_data = self.cmb_emp.currentData()
        if not emp_data:
            return
        d_joined = self.dt_joined.date().toPython()
        d_resigned = self.dt_resigned.date().toPython()
        basic = Decimal(str(self.spn_basic.value()))

        res = GratuityEngine.calculate_gratuity(basic, d_joined, d_resigned)
        self._calculated_gratuity = res["gratuity_amount"]

        if res["eligible"]:
            self.lbl_eligibility.setText(f"ELIGIBLE ({res['years_of_service']} completed years)")
            self.lbl_eligibility.setStyleSheet("color: #10B981; font-weight: 700;")
        else:
            self.lbl_eligibility.setText(f"NOT ELIGIBLE ({res['years_of_service']} years service < 5 years)")
            self.lbl_eligibility.setStyleSheet("color: #EF4444; font-weight: 700;")

        self.lbl_gratuity.setText(format_currency(self._calculated_gratuity))
        self.update_total_settlement()

    def update_total_settlement(self):
        grat = getattr(self, "_calculated_gratuity", Decimal("0.00"))
        unpaid = Decimal(str(self.spn_unpaid_sal.value()))
        leave_enc = Decimal(str(self.spn_leave_encash.value()))
        loan_ded = Decimal(str(self.spn_loan_deduct.value()))

        net = grat + unpaid + leave_enc - loan_ded
        self.lbl_net_settlement.setText(format_currency(net))
        self._net_settlement = net

    def save(self):
        emp_data = self.cmb_emp.currentData()
        if not emp_data:
            return
        emp_id = emp_data["id"]
        res = GratuityEngine.calculate_gratuity(
            Decimal(str(self.spn_basic.value())),
            self.dt_joined.date().toPython(),
            self.dt_resigned.date().toPython()
        )

        sql = """
            INSERT INTO final_settlements (
                employee_id, settlement_date, reason, years_of_service, last_drawn_basic,
                gratuity_amount, unpaid_salary, leave_encashment, outstanding_loans_deduction,
                net_settlement_amount, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Approved')
        """
        params = (
            emp_id,
            self.dt_resigned.date().toString("yyyy-MM-dd"),
            self.cmb_reason.currentText(),
            res["years_of_service"],
            float(self.spn_basic.value()),
            float(self._calculated_gratuity),
            float(self.spn_unpaid_sal.value()),
            float(self.spn_leave_encash.value()),
            float(self.spn_loan_deduct.value()),
            float(self._net_settlement)
        )
        DatabaseManager.execute_insert(sql, params)
        QMessageBox.information(self, "Success", "Final settlement recorded successfully.")
        self.accept()


class GratuitySettlementView(QWidget):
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
        lbl_title = QLabel("Gratuity & Final Settlements")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: 700; color: #1B365D;")
        lbl_sub = QLabel("Payment of Gratuity Act No. 12 of 1983 compliance and employee final departure settlements")
        lbl_sub.setStyleSheet("font-size: 12px; color: #64748B;")
        v_title.addWidget(lbl_title)
        v_title.addWidget(lbl_sub)
        h_bar.addLayout(v_title)
        h_bar.addStretch()

        btn_new_settlement = QPushButton("+ Create Final Settlement")
        btn_new_settlement.clicked.connect(self.create_settlement)
        h_bar.addWidget(btn_new_settlement)

        layout.addLayout(h_bar)

        # Settlements Table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "ID", "Emp No", "Full Name", "Settlement Date",
            "Service Years", "Gratuity Amount", "Net Settlement", "Status"
        ])
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        for col in [0, 1, 3, 4, 5, 6, 7]:
            self.table.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeToContents)
        layout.addWidget(self.table)

        self.load_settlements()

    def load_settlements(self):
        settlements = DatabaseManager.execute_query(
            """
            SELECT s.*, e.employee_number, e.full_name
            FROM final_settlements s
            JOIN employees e ON s.employee_id = e.id
            ORDER BY s.settlement_date DESC
            """
        )
        self.table.setRowCount(0)
        for s in settlements:
            row = self.table.rowCount()
            self.table.insertRow(row)

            self.table.setItem(row, 0, QTableWidgetItem(str(s["id"])))
            self.table.setItem(row, 1, QTableWidgetItem(s["employee_number"]))
            self.table.setItem(row, 2, QTableWidgetItem(s["full_name"]))
            self.table.setItem(row, 3, QTableWidgetItem(s["settlement_date"]))
            self.table.setItem(row, 4, QTableWidgetItem(str(s["years_of_service"])))
            self.table.setItem(row, 5, QTableWidgetItem(format_currency(s["gratuity_amount"])))

            net_item = QTableWidgetItem(format_currency(s["net_settlement_amount"]))
            net_item.setForeground(Qt.darkGreen)
            self.table.setItem(row, 6, net_item)

            lbl_st = QLabel(s["status"])
            lbl_st.setAlignment(Qt.AlignCenter)
            lbl_st.setObjectName("BadgeSuccess" if s["status"] == "Approved" else "BadgeWarning")
            self.table.setCellWidget(row, 7, lbl_st)

    def create_settlement(self):
        dlg = FinalSettlementDialog(parent=self)
        if dlg.exec() == QDialog.Accepted:
            self.load_settlements()
