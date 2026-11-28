"""
Employee Management View.
Comprehensive employee database with search, filters, full CRUD dialog,
EPF uniqueness validation, status management, and Excel/CSV export.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView, QDialog,
    QTabWidget, QFormLayout, QDateEdit, QSpinBox, QDoubleSpinBox, QMessageBox,
    QFileDialog
)
from PySide6.QtCore import Qt, QDate
from ...core.config import format_currency
from ...database.connection import DatabaseManager
from ...services.employee_service import EmployeeService


class EmployeeDialog(QDialog):
    """Complete 4-tab employee registration & editing form."""
    def __init__(self, employee_id: int = None, parent=None):
        super().__init__(parent)
        self.employee_id = employee_id
        self.setWindowTitle("Register Employee" if not employee_id else "Edit Employee Profile")
        self.resize(700, 520)
        self.init_ui()
        if employee_id:
            self.load_employee()

    def init_ui(self):
        v = QVBoxLayout(self)
        v.setSpacing(12)

        self.tabs = QTabWidget()

        # TAB 1: Personal Details
        t1 = QWidget()
        f1 = QFormLayout(t1)
        self.txt_emp_no = QLineEdit()
        self.txt_full_name = QLineEdit()
        self.txt_initials = QLineEdit()
        self.txt_nic = QLineEdit()
        self.dt_dob = QDateEdit(calendarPopup=True)
        self.dt_dob.setDate(QDate(1995, 1, 1))
        self.cmb_gender = QComboBox()
        self.cmb_gender.addItems(["Male", "Female", "Other"])
        self.txt_address = QLineEdit()
        self.txt_phone = QLineEdit()
        self.txt_emergency = QLineEdit()
        self.txt_email = QLineEdit()

        f1.addRow("Employee Number *:", self.txt_emp_no)
        f1.addRow("Full Legal Name *:", self.txt_full_name)
        f1.addRow("Name with Initials:", self.txt_initials)
        f1.addRow("NIC Number *:", self.txt_nic)
        f1.addRow("Date of Birth:", self.dt_dob)
        f1.addRow("Gender:", self.cmb_gender)
        f1.addRow("Residential Address:", self.txt_address)
        f1.addRow("Contact Number:", self.txt_phone)
        f1.addRow("Emergency Contact:", self.txt_emergency)
        f1.addRow("Email Address:", self.txt_email)
        self.tabs.addTab(t1, "1. Personal Details")

        # TAB 2: Employment Details
        t2 = QWidget()
        f2 = QFormLayout(t2)
        self.dt_joined = QDateEdit(calendarPopup=True)
        self.dt_joined.setDate(QDate.currentDate())
        self.cmb_type = QComboBox()
        self.cmb_type.addItems(["Permanent", "Probation", "Contract", "Trainee", "Casual"])
        self.cmb_dept = QComboBox()
        self.cmb_desig = QComboBox()
        self.load_depts_and_desigs()

        self.txt_location = QLineEdit("Head Office")
        self.txt_manager = QLineEdit()
        self.cmb_status = QComboBox()
        self.cmb_status.addItems(["Active", "Inactive", "Resigned", "Terminated", "Retired"])

        f2.addRow("Date Joined *:", self.dt_joined)
        f2.addRow("Employment Type:", self.cmb_type)
        f2.addRow("Department:", self.cmb_dept)
        f2.addRow("Designation:", self.cmb_desig)
        f2.addRow("Work Location:", self.txt_location)
        f2.addRow("Reporting Manager:", self.txt_manager)
        f2.addRow("Employment Status:", self.cmb_status)
        self.tabs.addTab(t2, "2. Employment Details")

        # TAB 3: Statutory Details
        t3 = QWidget()
        f3 = QFormLayout(t3)
        self.txt_epf_no = QLineEdit()
        self.dt_epf_start = QDateEdit(calendarPopup=True)
        self.dt_epf_start.setDate(QDate.currentDate())
        self.txt_etf_no = QLineEdit()
        self.cmb_apit = QComboBox()
        self.cmb_apit.addItems(["Primary", "Secondary", "Exempt"])

        lbl_epf_note = QLabel("Note: Under Sri Lankan Labour law, EPF numbers are unique and must never be reassigned.")
        lbl_epf_note.setStyleSheet("color: #64748B; font-size: 11px; font-style: italic;")

        f3.addRow("EPF Member Number *:", self.txt_epf_no)
        f3.addRow("", lbl_epf_note)
        f3.addRow("EPF Membership Start Date:", self.dt_epf_start)
        f3.addRow("ETF Number (or Remittance Ref):", self.txt_etf_no)
        f3.addRow("APIT Tax Status:", self.cmb_apit)
        self.tabs.addTab(t3, "3. Statutory Details")

        # TAB 4: Salary & Bank Details
        t4 = QWidget()
        f4 = QFormLayout(t4)
        self.spn_basic = QDoubleSpinBox()
        self.spn_basic.setMaximum(99999999.00)
        self.spn_basic.setDecimals(2)
        self.spn_basic.setValue(50000.00)
        self.spn_basic.setPrefix("Rs. ")

        self.cmb_frequency = QComboBox()
        self.cmb_frequency.addItems(["Monthly", "Bi-Weekly", "Weekly"])
        self.txt_bank_name = QLineEdit()
        self.txt_bank_branch = QLineEdit()
        self.txt_acc_holder = QLineEdit()
        self.txt_acc_no = QLineEdit()
        self.cmb_shift = QComboBox()
        self.load_shifts()

        f4.addRow("Basic Monthly Salary (LKR) *:", self.spn_basic)
        f4.addRow("Payment Frequency:", self.cmb_frequency)
        f4.addRow("Bank Name:", self.txt_bank_name)
        f4.addRow("Bank Branch:", self.txt_bank_branch)
        f4.addRow("Account Holder Name:", self.txt_acc_holder)
        f4.addRow("Bank Account Number:", self.txt_acc_no)
        f4.addRow("Assigned Shift:", self.cmb_shift)
        self.tabs.addTab(t4, "4. Salary & Bank")

        v.addWidget(self.tabs)

        # Buttons
        h_btn = QHBoxLayout()
        h_btn.addStretch()
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setObjectName("SecondaryBtn")
        btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("Save Employee")
        btn_save.clicked.connect(self.save)
        h_btn.addWidget(btn_cancel)
        h_btn.addWidget(btn_save)
        v.addLayout(h_btn)

    def load_depts_and_desigs(self):
        depts = DatabaseManager.execute_query("SELECT id, name FROM departments")
        for d in depts:
            self.cmb_dept.addItem(d["name"], d["id"])
        desigs = DatabaseManager.execute_query("SELECT id, title FROM designations")
        for des in desigs:
            self.cmb_desig.addItem(des["title"], des["id"])

    def load_shifts(self):
        shifts = DatabaseManager.execute_query("SELECT id, name FROM shifts")
        for s in shifts:
            self.cmb_shift.addItem(s["name"], s["id"])

    def load_employee(self):
        emp = EmployeeService.get_employee_by_id(self.employee_id)
        if not emp:
            return
        self.txt_emp_no.setText(emp["employee_number"])
        self.txt_full_name.setText(emp["full_name"])
        self.txt_initials.setText(emp.get("name_with_initials", ""))
        self.txt_nic.setText(emp["nic_number"])
        self.txt_address.setText(emp.get("address", ""))
        self.txt_phone.setText(emp.get("contact_number", ""))
        self.txt_emergency.setText(emp.get("emergency_contact", ""))
        self.txt_email.setText(emp.get("email", ""))
        self.txt_epf_no.setText(emp.get("epf_member_number", ""))
        self.txt_etf_no.setText(emp.get("etf_member_number", ""))
        self.spn_basic.setValue(float(emp["basic_salary"]))
        self.txt_bank_name.setText(emp.get("bank_name", ""))
        self.txt_bank_branch.setText(emp.get("bank_branch", ""))
        self.txt_acc_holder.setText(emp.get("account_holder", ""))
        self.txt_acc_no.setText(emp.get("bank_account_number", ""))

    def save(self):
        if not self.txt_emp_no.text().strip() or not self.txt_full_name.text().strip() or not self.txt_nic.text().strip():
            QMessageBox.warning(self, "Validation Error", "Please fill in all mandatory fields: Employee No, Full Name, and NIC.")
            return

        data = {
            "employee_number": self.txt_emp_no.text().strip(),
            "full_name": self.txt_full_name.text().strip(),
            "name_with_initials": self.txt_initials.text().strip(),
            "nic_number": self.txt_nic.text().strip(),
            "date_of_birth": self.dt_dob.date().toString("yyyy-MM-dd"),
            "gender": self.cmb_gender.currentText(),
            "address": self.txt_address.text().strip(),
            "contact_number": self.txt_phone.text().strip(),
            "emergency_contact": self.txt_emergency.text().strip(),
            "email": self.txt_email.text().strip(),
            "date_joined": self.dt_joined.date().toString("yyyy-MM-dd"),
            "employment_type": self.cmb_type.currentText(),
            "department_id": self.cmb_dept.currentData(),
            "designation_id": self.cmb_desig.currentData(),
            "work_location": self.txt_location.text().strip(),
            "reporting_manager": self.txt_manager.text().strip(),
            "employment_status": self.cmb_status.currentText(),
            "epf_member_number": self.txt_epf_no.text().strip() or None,
            "epf_membership_start_date": self.dt_epf_start.date().toString("yyyy-MM-dd"),
            "etf_member_number": self.txt_etf_no.text().strip() or None,
            "apit_tax_status": self.cmb_apit.currentText(),
            "basic_salary": self.spn_basic.value(),
            "payment_frequency": self.cmb_frequency.currentText(),
            "bank_name": self.txt_bank_name.text().strip(),
            "bank_branch": self.txt_bank_branch.text().strip(),
            "account_holder": self.txt_acc_holder.text().strip(),
            "bank_account_number": self.txt_acc_no.text().strip(),
            "default_shift_id": self.cmb_shift.currentData()
        }

        try:
            if not self.employee_id:
                EmployeeService.create_employee(data)
                QMessageBox.information(self, "Success", "Employee registered successfully.")
            else:
                EmployeeService.update_employee(self.employee_id, data)
                QMessageBox.information(self, "Success", "Employee profile updated successfully.")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error Saving Employee", str(e))


class EmployeeView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        # Header Title and Action Bar
        h_bar = QHBoxLayout()
        v_title = QVBoxLayout()
        lbl_title = QLabel("Employee Management")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: 700; color: #1B365D;")
        lbl_sub = QLabel("Comprehensive personnel profiles, statutory EPF/ETF numbers, salary and bank records")
        lbl_sub.setStyleSheet("font-size: 12px; color: #64748B;")
        v_title.addWidget(lbl_title)
        v_title.addWidget(lbl_sub)
        h_bar.addLayout(v_title)
        h_bar.addStretch()

        btn_add = QPushButton("+ Register New Employee")
        btn_add.clicked.connect(self.add_employee)
        h_bar.addWidget(btn_add)

        layout.addLayout(h_bar)

        # Filter Bar
        f_bar = QHBoxLayout()
        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("Search by Name, Employee Number, NIC or EPF Number...")
        self.txt_search.textChanged.connect(self.load_employees)
        f_bar.addWidget(self.txt_search, 2)

        self.cmb_status_filter = QComboBox()
        self.cmb_status_filter.addItems(["All", "Active", "Inactive", "Resigned", "Terminated"])
        self.cmb_status_filter.currentTextChanged.connect(self.load_employees)
        f_bar.addWidget(self.cmb_status_filter, 1)

        btn_export = QPushButton("Export Employees (CSV)")
        btn_export.setObjectName("SecondaryBtn")
        btn_export.clicked.connect(self.export_csv)
        f_bar.addWidget(btn_export)

        layout.addLayout(f_bar)

        # Employee Table
        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "ID", "Emp No", "Full Name", "NIC Number", "Department",
            "Designation", "Basic Salary", "EPF Number", "Status"
        ])
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        for col in [0, 1, 3, 4, 5, 6, 7, 8]:
            self.table.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeToContents)
        self.table.doubleClicked.connect(self.edit_selected)
        layout.addWidget(self.table)

        # Bottom Action Buttons
        b_bar = QHBoxLayout()
        btn_edit = QPushButton("Edit Profile")
        btn_edit.setObjectName("SecondaryBtn")
        btn_edit.clicked.connect(self.edit_selected)
        b_bar.addWidget(btn_edit)

        btn_toggle = QPushButton("Toggle Active / Deactivate")
        btn_toggle.setObjectName("SecondaryBtn")
        btn_toggle.clicked.connect(self.toggle_status)
        b_bar.addWidget(btn_toggle)
        b_bar.addStretch()

        layout.addLayout(b_bar)
        self.load_employees()

    def load_employees(self):
        status = self.cmb_status_filter.currentText()
        search = self.txt_search.text().strip()
        employees = EmployeeService.get_all_employees(status_filter=status, search=search)

        self.table.setRowCount(0)
        for emp in employees:
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(str(emp["id"])))
            self.table.setItem(row, 1, QTableWidgetItem(emp["employee_number"]))
            self.table.setItem(row, 2, QTableWidgetItem(emp["full_name"]))
            self.table.setItem(row, 3, QTableWidgetItem(emp["nic_number"]))
            self.table.setItem(row, 4, QTableWidgetItem(emp["department_name"] or "-"))
            self.table.setItem(row, 5, QTableWidgetItem(emp["designation_title"] or "-"))
            self.table.setItem(row, 6, QTableWidgetItem(format_currency(emp["basic_salary"])))
            self.table.setItem(row, 7, QTableWidgetItem(emp["epf_member_number"] or "-"))

            lbl_st = QLabel(emp["employment_status"])
            lbl_st.setAlignment(Qt.AlignCenter)
            lbl_st.setObjectName("BadgeSuccess" if emp["employment_status"] == "Active" else "BadgeWarning")
            self.table.setCellWidget(row, 8, lbl_st)

    def add_employee(self):
        dlg = EmployeeDialog(parent=self)
        if dlg.exec() == QDialog.Accepted:
            self.load_employees()

    def edit_selected(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Select Employee", "Please select an employee row to edit.")
            return
        emp_id = int(self.table.item(row, 0).text())
        dlg = EmployeeDialog(employee_id=emp_id, parent=self)
        if dlg.exec() == QDialog.Accepted:
            self.load_employees()

    def toggle_status(self):
        row = self.table.currentRow()
        if row < 0:
            return
        emp_id = int(self.table.item(row, 0).text())
        emp = EmployeeService.get_employee_by_id(emp_id)
        new_status = "Inactive" if emp["employment_status"] == "Active" else "Active"
        EmployeeService.set_employee_status(emp_id, new_status, "Toggled from Employee Management interface")
        self.load_employees()

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export Employees", "employees.csv", "CSV Files (*.csv)")
        if not path:
            return
        import csv
        emps = EmployeeService.get_all_employees()
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["Emp No", "Full Name", "NIC", "Department", "Designation", "Joined Date", "Basic Salary", "EPF No", "Bank", "Account", "Status"])
            for e in emps:
                w.writerow([
                    e["employee_number"], e["full_name"], e["nic_number"], e["department_name"],
                    e["designation_title"], e["date_joined"], e["basic_salary"], e["epf_member_number"],
                    e["bank_name"], e["bank_account_number"], e["employment_status"]
                ])
        QMessageBox.information(self, "Export Complete", f"Exported {len(emps)} employees to {path}.")
