"""
Bonuses and Allowances Management View.
Record and view individual and bulk bonuses (Attendance, Performance, Festival, Transport)
with statutory EPF, ETF, and APIT tax applicability flags.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QMessageBox, QDialog, QFormLayout,
    QLineEdit, QComboBox, QDoubleSpinBox, QDateEdit, QCheckBox
)
from PySide6.QtCore import Qt, QDate
from ...core.config import format_currency
from ...database.connection import DatabaseManager


class BonusDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Record Employee Bonus / Allowance")
        self.resize(440, 320)
        self.init_ui()

    def init_ui(self):
        v = QVBoxLayout(self)
        f = QFormLayout()

        self.cmb_emp = QComboBox()
        emps = DatabaseManager.execute_query("SELECT id, employee_number, full_name FROM employees WHERE employment_status = 'Active'")
        for e in emps:
            self.cmb_emp.addItem(f"{e['employee_number']} - {e['full_name']}", e["id"])

        self.cmb_cat = QComboBox()
        self.cmb_cat.addItems([
            "Attendance Bonus", "Performance Bonus", "New Year Bonus",
            "Yearly Bonus", "Festival Bonus", "Transport Allowance",
            "Special Allowance", "Food Allowance", "Other Allowance"
        ])

        self.spn_amount = QDoubleSpinBox()
        self.spn_amount.setMaximum(99999999.00)
        self.spn_amount.setValue(5000.00)
        self.spn_amount.setPrefix("Rs. ")

        self.dt_date = QDateEdit(calendarPopup=True)
        self.dt_date.setDate(QDate.currentDate())

        self.chk_epf = QCheckBox("EPF Applicable")
        self.chk_etf = QCheckBox("ETF Applicable")
        self.chk_tax = QCheckBox("Taxable (APIT)")
        self.chk_tax.setChecked(True)

        self.txt_desc = QLineEdit()

        f.addRow("Employee *:", self.cmb_emp)
        f.addRow("Category *:", self.cmb_cat)
        f.addRow("Amount (LKR) *:", self.spn_amount)
        f.addRow("Date *:", self.dt_date)
        f.addRow("", self.chk_epf)
        f.addRow("", self.chk_etf)
        f.addRow("", self.chk_tax)
        f.addRow("Description:", self.txt_desc)
        v.addLayout(f)

        h = QHBoxLayout()
        h.addStretch()
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setObjectName("SecondaryBtn")
        btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("Save Bonus")
        btn_save.clicked.connect(self.save)
        h.addWidget(btn_cancel)
        h.addWidget(btn_save)
        v.addLayout(h)

    def save(self):
        amt = self.spn_amount.value()
        if amt <= 0:
            return
        sql = """
            INSERT INTO employee_bonuses (employee_id, category_name, amount, bonus_date, is_epf_applicable, is_etf_applicable, is_taxable, description)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        DatabaseManager.execute_insert(sql, (
            self.cmb_emp.currentData(),
            self.cmb_cat.currentText(),
            amt,
            self.dt_date.date().toString("yyyy-MM-dd"),
            1 if self.chk_epf.isChecked() else 0,
            1 if self.chk_etf.isChecked() else 0,
            1 if self.chk_tax.isChecked() else 0,
            self.txt_desc.text().strip()
        ))
        QMessageBox.information(self, "Success", "Bonus/Allowance recorded successfully.")
        self.accept()


class BonusesAllowancesView(QWidget):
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
        lbl_title = QLabel("Bonuses & Allowances")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: 700; color: #1B365D;")
        lbl_sub = QLabel("Attendance bonuses, performance incentives, festival allowances, and special payments")
        lbl_sub.setStyleSheet("font-size: 12px; color: #64748B;")
        v_title.addWidget(lbl_title)
        v_title.addWidget(lbl_sub)
        h_bar.addLayout(v_title)
        h_bar.addStretch()

        btn_add = QPushButton("+ Add Bonus / Allowance")
        btn_add.clicked.connect(self.add_bonus)
        h_bar.addWidget(btn_add)

        layout.addLayout(h_bar)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "ID", "Emp No", "Employee Name", "Category",
            "Amount (LKR)", "Date", "EPF / ETF", "Description"
        ])
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        for col in [0, 1, 3, 4, 5, 6, 7]:
            self.table.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeToContents)
        layout.addWidget(self.table)

        self.load_bonuses()

    def load_bonuses(self):
        bonuses = DatabaseManager.execute_query(
            """
            SELECT eb.*, e.employee_number, e.full_name
            FROM employee_bonuses eb
            JOIN employees e ON eb.employee_id = e.id
            ORDER BY eb.bonus_date DESC
            """
        )
        self.table.setRowCount(0)
        for b in bonuses:
            row = self.table.rowCount()
            self.table.insertRow(row)

            self.table.setItem(row, 0, QTableWidgetItem(str(b["id"])))
            self.table.setItem(row, 1, QTableWidgetItem(b["employee_number"]))
            self.table.setItem(row, 2, QTableWidgetItem(b["full_name"]))
            self.table.setItem(row, 3, QTableWidgetItem(b["category_name"]))

            amt_item = QTableWidgetItem(format_currency(b["amount"]))
            amt_item.setForeground(Qt.darkGreen)
            self.table.setItem(row, 4, amt_item)

            self.table.setItem(row, 5, QTableWidgetItem(b["bonus_date"]))

            epf_etf = f"EPF: {'Yes' if b['is_epf_applicable'] else 'No'} | ETF: {'Yes' if b['is_etf_applicable'] else 'No'}"
            self.table.setItem(row, 6, QTableWidgetItem(epf_etf))
            self.table.setItem(row, 7, QTableWidgetItem(b.get("description") or "-"))

    def add_bonus(self):
        dlg = BonusDialog(parent=self)
        if dlg.exec() == QDialog.Accepted:
            self.load_bonuses()
