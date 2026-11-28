"""
Deductions Management View.
Manage employee deduction categories (No Pay, Advance, Loan, Welfare, Other)
and record individual deductions with audit logging.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QMessageBox, QDialog, QFormLayout,
    QLineEdit, QComboBox, QDoubleSpinBox, QDateEdit
)
from PySide6.QtCore import Qt, QDate
from ...core.config import format_currency
from ...database.connection import DatabaseManager


class DeductionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Record Employee Deduction")
        self.resize(420, 300)
        v = QVBoxLayout(self)
        f = QFormLayout()

        self.cmb_emp = QComboBox()
        emps = DatabaseManager.execute_query("SELECT id, employee_number, full_name FROM employees WHERE employment_status = 'Active'")
        for e in emps:
            self.cmb_emp.addItem(f"{e['employee_number']} - {e['full_name']}", e["id"])

        self.cmb_cat = QComboBox()
        cats = DatabaseManager.execute_query("SELECT id, name FROM deduction_categories")
        for c in cats:
            self.cmb_cat.addItem(c["name"], c["id"])

        self.spn_amount = QDoubleSpinBox()
        self.spn_amount.setMaximum(99999999.00)
        self.spn_amount.setPrefix("Rs. ")

        self.dt_date = QDateEdit(calendarPopup=True)
        self.dt_date.setDate(QDate.currentDate())

        self.txt_desc = QLineEdit()
        self.txt_ref = QLineEdit()

        f.addRow("Employee *:", self.cmb_emp)
        f.addRow("Deduction Category *:", self.cmb_cat)
        f.addRow("Deduction Amount *:", self.spn_amount)
        f.addRow("Effective Date *:", self.dt_date)
        f.addRow("Description:", self.txt_desc)
        f.addRow("Reference No:", self.txt_ref)
        v.addLayout(f)

        h = QHBoxLayout()
        h.addStretch()
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setObjectName("SecondaryBtn")
        btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("Save Deduction")
        btn_save.clicked.connect(self.save)
        h.addWidget(btn_cancel)
        h.addWidget(btn_save)
        v.addLayout(h)

    def save(self):
        amt = self.spn_amount.value()
        if amt <= 0:
            QMessageBox.warning(self, "Validation", "Amount must be greater than zero.")
            return

        sql = """
            INSERT INTO employee_deductions (employee_id, category_id, amount, deduction_date, description, reference)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        DatabaseManager.execute_insert(sql, (
            self.cmb_emp.currentData(),
            self.cmb_cat.currentData(),
            amt,
            self.dt_date.date().toString("yyyy-MM-dd"),
            self.txt_desc.text().strip(),
            self.txt_ref.text().strip()
        ))
        QMessageBox.information(self, "Success", "Employee deduction recorded.")
        self.accept()


class DeductionsView(QWidget):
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
        lbl_title = QLabel("Deductions Management")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: 700; color: #1B365D;")
        lbl_sub = QLabel("Salary advances, loans, no-pay, late deductions, and voluntary payroll deductions")
        lbl_sub.setStyleSheet("font-size: 12px; color: #64748B;")
        v_title.addWidget(lbl_title)
        v_title.addWidget(lbl_sub)
        h_bar.addLayout(v_title)
        h_bar.addStretch()

        btn_add = QPushButton("+ Add Deduction Entry")
        btn_add.clicked.connect(self.add_deduction)
        h_bar.addWidget(btn_add)

        layout.addLayout(h_bar)

        # Deductions Table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "ID", "Emp No", "Employee Name", "Category",
            "Amount (LKR)", "Date", "Description"
        ])
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        for col in [0, 1, 3, 4, 5, 6]:
            self.table.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeToContents)
        layout.addWidget(self.table)

        self.load_deductions()

    def load_deductions(self):
        deductions = DatabaseManager.execute_query(
            """
            SELECT ed.*, e.employee_number, e.full_name, dc.name as category_name
            FROM employee_deductions ed
            JOIN employees e ON ed.employee_id = e.id
            JOIN deduction_categories dc ON ed.category_id = dc.id
            ORDER BY ed.deduction_date DESC
            """
        )
        self.table.setRowCount(0)
        for d in deductions:
            row = self.table.rowCount()
            self.table.insertRow(row)

            self.table.setItem(row, 0, QTableWidgetItem(str(d["id"])))
            self.table.setItem(row, 1, QTableWidgetItem(d["employee_number"]))
            self.table.setItem(row, 2, QTableWidgetItem(d["full_name"]))
            self.table.setItem(row, 3, QTableWidgetItem(d["category_name"]))

            amt_item = QTableWidgetItem(format_currency(d["amount"]))
            amt_item.setForeground(Qt.red)
            self.table.setItem(row, 4, amt_item)

            self.table.setItem(row, 5, QTableWidgetItem(d["deduction_date"]))
            self.table.setItem(row, 6, QTableWidgetItem(d.get("description") or "-"))

    def add_deduction(self):
        dlg = DeductionDialog(parent=self)
        if dlg.exec() == QDialog.Accepted:
            self.load_deductions()
