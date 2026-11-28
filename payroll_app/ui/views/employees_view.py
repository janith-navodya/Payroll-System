"""
Simplified Employees Section for Sri Lankan Payroll Management System.
Tailored for 20-25 employees with clean interface, quick search,
simplified Add Employee modal, and 4-tab employee detail viewer.
"""

from decimal import Decimal
from typing import Optional, Dict, Any
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView, QDialog,
    QTabWidget, QFormLayout, QDateEdit, QDoubleSpinBox, QMessageBox,
    QFrame
)
from PySide6.QtCore import Qt, QDate
from ...core.config import format_currency
from ...database.connection import DatabaseManager
from ...services.employee_service import EmployeeService


class SimpleAddEditEmployeeDialog(QDialog):
    """
    Clean, focused modal dialog with only the necessary employee fields.
    """
    def __init__(self, employee_id: Optional[int] = None, parent=None):
        super().__init__(parent)
        self.employee_id = employee_id
        self.setWindowTitle("Edit Employee" if employee_id else "Add New Employee")
        self.resize(540, 580)
        self.init_ui()
        if employee_id:
            self.load_data()

    def init_ui(self):
        v_main = QVBoxLayout(self)
        v_main.setContentsMargins(24, 20, 24, 20)
        v_main.setSpacing(14)

        # Header Title
        lbl_title = QLabel("Employee Information" if self.employee_id else "Register New Employee")
        lbl_title.setObjectName("SectionTitle")
        v_main.addWidget(lbl_title)

        form_frame = QFrame()
        form_frame.setObjectName("CardWidget")
        form = QFormLayout(form_frame)
        form.setContentsMargins(16, 16, 16, 16)
        form.setSpacing(10)

        self.txt_emp_no = QLineEdit()
        self.txt_emp_no.setPlaceholderText("e.g. EMP-001")
        self.txt_emp_no.setMinimumHeight(28)

        self.txt_full_name = QLineEdit()
        self.txt_full_name.setPlaceholderText("Full Legal Name")
        self.txt_full_name.setMinimumHeight(28)

        self.txt_nic = QLineEdit()
        self.txt_nic.setPlaceholderText("e.g. 199012345678 or 901234567V")
        self.txt_nic.setMinimumHeight(28)

        self.txt_phone = QLineEdit()
        self.txt_phone.setPlaceholderText("e.g. 0771234567")
        self.txt_phone.setMinimumHeight(28)

        self.spn_basic = QDoubleSpinBox()
        self.spn_basic.setRange(0, 10000000)
        self.spn_basic.setDecimals(2)
        self.spn_basic.setPrefix("Rs. ")
        self.spn_basic.setValue(50000.00)
        self.spn_basic.setMinimumHeight(28)

        self.txt_epf_no = QLineEdit()
        self.txt_epf_no.setPlaceholderText("EPF Member Number (e.g. 101)")
        self.txt_epf_no.setMinimumHeight(28)

        self.dt_joined = QDateEdit(calendarPopup=True)
        self.dt_joined.setDate(QDate.currentDate())
        self.dt_joined.setMinimumHeight(28)

        self.txt_designation = QLineEdit()
        self.txt_designation.setPlaceholderText("e.g. Accounts Officer / Supervisor")
        self.txt_designation.setMinimumHeight(28)

        self.cmb_status = QComboBox()
        self.cmb_status.addItems(["Active", "Inactive"])
        self.cmb_status.setMinimumHeight(28)

        self.txt_address = QLineEdit()
        self.txt_address.setPlaceholderText("Residential Address (Optional)")
        self.txt_address.setMinimumHeight(28)

        self.txt_bank_name = QLineEdit()
        self.txt_bank_name.setPlaceholderText("e.g. Bank of Ceylon / Commercial Bank")
        self.txt_bank_name.setMinimumHeight(28)

        self.txt_acc_no = QLineEdit()
        self.txt_acc_no.setPlaceholderText("Account Number")
        self.txt_acc_no.setMinimumHeight(28)

        self.txt_branch = QLineEdit()
        self.txt_branch.setPlaceholderText("Branch Name")
        self.txt_branch.setMinimumHeight(28)

        form.addRow("Employee ID *:", self.txt_emp_no)
        form.addRow("Full Name *:", self.txt_full_name)
        form.addRow("NIC Number *:", self.txt_nic)
        form.addRow("Contact Number:", self.txt_phone)
        form.addRow("Basic Salary (LKR) *:", self.spn_basic)
        form.addRow("EPF Member Number *:", self.txt_epf_no)
        form.addRow("Date Joined *:", self.dt_joined)
        form.addRow("Designation:", self.txt_designation)
        form.addRow("Status:", self.cmb_status)
        form.addRow("Address:", self.txt_address)
        form.addRow("Bank Name:", self.txt_bank_name)
        form.addRow("Account Number:", self.txt_acc_no)
        form.addRow("Branch:", self.txt_branch)

        v_main.addWidget(form_frame)

        # Buttons
        h_btn = QHBoxLayout()
        h_btn.addStretch()

        btn_cancel = QPushButton("Cancel")
        btn_cancel.setObjectName("SecondaryBtn")
        btn_cancel.setMinimumHeight(32)
        btn_cancel.setFixedWidth(90)
        btn_cancel.clicked.connect(self.reject)

        btn_save = QPushButton("Save Employee")
        btn_save.setObjectName("PrimaryBtn")
        btn_save.setMinimumHeight(32)
        btn_save.setFixedWidth(130)
        btn_save.clicked.connect(self.save_employee)

        h_btn.addWidget(btn_cancel)
        h_btn.addWidget(btn_save)
        v_main.addLayout(h_btn)

    def load_data(self):
        emp = EmployeeService.get_employee_by_id(self.employee_id)
        if not emp:
            return
        self.txt_emp_no.setText(emp["employee_number"])
        self.txt_emp_no.setEnabled(False)
        self.txt_full_name.setText(emp["full_name"])
        self.txt_nic.setText(emp["nic_number"])
        self.txt_phone.setText(emp.get("contact_number") or emp.get("phone_primary") or "")
        self.spn_basic.setValue(float(emp.get("basic_salary") or 0))
        self.txt_epf_no.setText(emp.get("epf_member_number") or "")
        if emp.get("date_joined"):
            self.dt_joined.setDate(QDate.fromString(str(emp["date_joined"]), "yyyy-MM-dd"))
        elif emp.get("date_of_joining"):
            self.dt_joined.setDate(QDate.fromString(str(emp["date_of_joining"]), "yyyy-MM-dd"))
        self.txt_designation.setText(emp.get("designation_title") or "")
        self.cmb_status.setCurrentText(emp.get("employment_status") or "Active")
        self.txt_address.setText(emp.get("address") or emp.get("residential_address") or "")
        self.txt_bank_name.setText(emp.get("bank_name") or "")
        self.txt_acc_no.setText(emp.get("bank_account_number") or "")
        self.txt_branch.setText(emp.get("bank_branch") or "")

    def save_employee(self):
        emp_no = self.txt_emp_no.text().strip()
        name = self.txt_full_name.text().strip()
        nic = self.txt_nic.text().strip()
        epf_no = self.txt_epf_no.text().strip()

        if not emp_no or not name or not nic or not epf_no:
            QMessageBox.warning(self, "Validation Error", "Please fill all mandatory fields: Employee ID, Full Name, NIC, and EPF Number.")
            return

        basic = self.spn_basic.value()
        status = self.cmb_status.currentText()
        phone = self.txt_phone.text().strip()
        joined = self.dt_joined.date().toString("yyyy-MM-dd")
        desig = self.txt_designation.text().strip()
        address = self.txt_address.text().strip()
        bank = self.txt_bank_name.text().strip()
        acc = self.txt_acc_no.text().strip()
        branch = self.txt_branch.text().strip()

        # Check designation or insert if needed
        desig_id = None
        if desig:
            d_rows = DatabaseManager.execute_query("SELECT id FROM designations WHERE title = ?", (desig,))
            if d_rows:
                desig_id = d_rows[0]["id"]
            else:
                desig_id = DatabaseManager.execute_insert("INSERT INTO designations (title) VALUES (?)", (desig,))

        try:
            if not self.employee_id:
                # Insert
                sql = """
                    INSERT INTO employees (
                        employee_number, full_name, nic_number, contact_number,
                        basic_salary, epf_member_number, date_joined, designation_id,
                        employment_status, address, bank_name, bank_account_number, bank_branch
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """
                DatabaseManager.execute_insert(
                    sql,
                    (emp_no, name, nic, phone, basic, epf_no, joined, desig_id, status, address, bank, acc, branch)
                )
                QMessageBox.information(self, "Success", f"Employee {name} registered successfully!")
            else:
                # Update
                sql = """
                    UPDATE employees SET
                        full_name = ?, nic_number = ?, contact_number = ?,
                        basic_salary = ?, epf_member_number = ?, date_joined = ?,
                        designation_id = ?, employment_status = ?, address = ?,
                        bank_name = ?, bank_account_number = ?, bank_branch = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """
                DatabaseManager.execute_update(
                    sql,
                    (name, nic, phone, basic, epf_no, joined, desig_id, status, address, bank, acc, branch, self.employee_id)
                )
                QMessageBox.information(self, "Success", f"Employee {name} updated successfully!")

            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Database Error", f"Failed to save employee:\n{str(e)}")


class EmployeeDetailViewDialog(QDialog):
    """
    Detailed 4-tab employee viewer:
    1. Personal Details
    2. Salary Details
    3. Attendance History
    4. Salary History
    """
    def __init__(self, employee_id: int, parent=None):
        super().__init__(parent)
        self.employee_id = employee_id
        self.emp = EmployeeService.get_employee_by_id(employee_id)
        emp_name = self.emp["full_name"] if self.emp else "Employee"
        self.setWindowTitle(f"Employee Profile - {emp_name}")
        self.resize(780, 560)
        self.init_ui()

    def init_ui(self):
        v_main = QVBoxLayout(self)
        v_main.setContentsMargins(20, 20, 20, 20)
        v_main.setSpacing(14)

        if not self.emp:
            v_main.addWidget(QLabel("Employee not found."))
            return

        tabs = QTabWidget()

        # TAB 1: Personal Details
        t1 = QWidget()
        f1 = QFormLayout(t1)
        f1.setContentsMargins(20, 20, 20, 20)
        f1.setSpacing(12)
        f1.addRow("Full Name:", QLabel(f"<b>{self.emp['full_name']}</b>"))
        f1.addRow("Employee ID:", QLabel(self.emp["employee_number"]))
        f1.addRow("NIC Number:", QLabel(self.emp["nic_number"]))
        f1.addRow("Contact Number:", QLabel(self.emp.get("contact_number") or self.emp.get("phone_primary") or "N/A"))
        f1.addRow("Address:", QLabel(self.emp.get("address") or self.emp.get("residential_address") or "N/A"))
        f1.addRow("Date Joined:", QLabel(str(self.emp.get("date_joined") or self.emp.get("date_of_joining") or "N/A")))
        f1.addRow("Designation:", QLabel(self.emp.get("designation_title") or "N/A"))
        f1.addRow("Status:", QLabel(self.emp.get("employment_status") or "Active"))
        tabs.addTab(t1, "1. Personal Details")

        # TAB 2: Salary Details
        t2 = QWidget()
        f2 = QFormLayout(t2)
        f2.setContentsMargins(20, 20, 20, 20)
        f2.setSpacing(12)
        basic_val = Decimal(str(self.emp.get("basic_salary") or 0))
        f2.addRow("Basic Salary:", QLabel(f"<b>{format_currency(basic_val)}</b>"))
        f2.addRow("Bank Name:", QLabel(self.emp.get("bank_name") or "N/A"))
        f2.addRow("Account Number:", QLabel(self.emp.get("bank_account_number") or "N/A"))
        f2.addRow("Branch:", QLabel(self.emp.get("bank_branch") or "N/A"))
        f2.addRow("EPF Member Number:", QLabel(self.emp.get("epf_member_number") or "N/A"))
        tabs.addTab(t2, "2. Salary Details")

        # TAB 3: Attendance History
        t3 = QWidget()
        v3 = QVBoxLayout(t3)
        v3.setContentsMargins(14, 14, 14, 14)
        v3.setSpacing(10)

        tbl_att = QTableWidget()
        tbl_att.setColumnCount(6)
        tbl_att.setHorizontalHeaderLabels(["Month/Date", "Scheduled", "Punched In", "Punched Out", "Late (Min)", "OT (Min)"])
        tbl_att.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        tbl_att.verticalHeader().setVisible(False)
        tbl_att.setAlternatingRowColors(True)

        att_records = DatabaseManager.execute_query(
            """SELECT attendance_date, scheduled_in, actual_in, scheduled_out, actual_out, late_minutes, ot_minutes
               FROM attendance WHERE employee_id = ? ORDER BY attendance_date DESC LIMIT 30""",
            (self.employee_id,)
        )
        tbl_att.setRowCount(len(att_records))
        for r_idx, r in enumerate(att_records):
            tbl_att.setItem(r_idx, 0, QTableWidgetItem(str(r["attendance_date"])))
            tbl_att.setItem(r_idx, 1, QTableWidgetItem(f"{r['scheduled_in'] or '-'} - {r['scheduled_out'] or '-'}"))
            tbl_att.setItem(r_idx, 2, QTableWidgetItem(r["actual_in"] or "-"))
            tbl_att.setItem(r_idx, 3, QTableWidgetItem(r["actual_out"] or "-"))
            tbl_att.setItem(r_idx, 4, QTableWidgetItem(str(r["late_minutes"] or 0)))
            tbl_att.setItem(r_idx, 5, QTableWidgetItem(str(r["ot_minutes"] or 0)))

        v3.addWidget(tbl_att)
        tabs.addTab(t3, "3. Attendance History")

        # TAB 4: Salary History
        t4 = QWidget()
        v4 = QVBoxLayout(t4)
        v4.setContentsMargins(14, 14, 14, 14)
        v4.setSpacing(10)

        tbl_sal = QTableWidget()
        tbl_sal.setColumnCount(7)
        tbl_sal.setHorizontalHeaderLabels(["Period", "Basic Salary", "OT Amount", "Allowances", "Deductions", "Net Salary", "Status"])
        tbl_sal.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        tbl_sal.verticalHeader().setVisible(False)
        tbl_sal.setAlternatingRowColors(True)

        sal_records = DatabaseManager.execute_query(
            """SELECT p.name as period_name, pd.basic_salary, pd.ot_amount,
                      (pd.allowances + pd.attendance_bonus + pd.other_bonuses) as total_allowances,
                      pd.total_employee_deductions, pd.net_salary, pr.status
               FROM payroll_details pd
               JOIN payroll_runs pr ON pd.run_id = pr.id
               JOIN payroll_periods p ON pr.period_id = p.id
               WHERE pd.employee_id = ? ORDER BY p.id DESC""",
            (self.employee_id,)
        )
        tbl_sal.setRowCount(len(sal_records))
        for r_idx, r in enumerate(sal_records):
            tbl_sal.setItem(r_idx, 0, QTableWidgetItem(str(r["period_name"])))
            tbl_sal.setItem(r_idx, 1, QTableWidgetItem(format_currency(Decimal(str(r["basic_salary"])))))
            tbl_sal.setItem(r_idx, 2, QTableWidgetItem(format_currency(Decimal(str(r["ot_amount"])))))
            tbl_sal.setItem(r_idx, 3, QTableWidgetItem(format_currency(Decimal(str(r["total_allowances"])))))
            tbl_sal.setItem(r_idx, 4, QTableWidgetItem(format_currency(Decimal(str(r["total_employee_deductions"])))))
            tbl_sal.setItem(r_idx, 5, QTableWidgetItem(format_currency(Decimal(str(r["net_salary"])))))
            tbl_sal.setItem(r_idx, 6, QTableWidgetItem(str(r["status"])))

        v4.addWidget(tbl_sal)
        tabs.addTab(t4, "4. Salary History")

        v_main.addWidget(tabs)

        btn_close = QPushButton("Close")
        btn_close.setObjectName("SecondaryBtn")
        btn_close.setFixedWidth(100)
        btn_close.clicked.connect(self.accept)
        v_main.addWidget(btn_close, alignment=Qt.AlignRight)


class EmployeesView(QWidget):
    """
    Main Employees section.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        self.refresh_employees()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 20, 24, 20)
        main_layout.setSpacing(14)

        # Header Title
        lbl_head = QLabel("EMPLOYEES MANAGEMENT")
        lbl_head.setObjectName("MainPageTitle")
        main_layout.addWidget(lbl_head)

        # Top Control Bar (Search + Filter + Add Employee)
        top_bar = QFrame()
        top_bar.setObjectName("CardWidget")
        h_top = QHBoxLayout(top_bar)
        h_top.setContentsMargins(16, 10, 16, 10)
        h_top.setSpacing(12)

        lbl_search = QLabel("Search:")
        lbl_search.setStyleSheet("font-weight: 600; color: #64748B;")
        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("Search by employee ID, name, or NIC...")
        self.txt_search.setMinimumHeight(32)
        self.txt_search.textChanged.connect(self.refresh_employees)

        lbl_status = QLabel("Status:")
        lbl_status.setStyleSheet("font-weight: 600; color: #64748B;")
        self.cmb_status = QComboBox()
        self.cmb_status.addItems(["All", "Active", "Inactive"])
        self.cmb_status.setMinimumHeight(32)
        self.cmb_status.currentTextChanged.connect(self.refresh_employees)

        self.btn_add_emp = QPushButton("+ Add Employee")
        self.btn_add_emp.setObjectName("PrimaryBtn")
        self.btn_add_emp.setMinimumHeight(32)
        self.btn_add_emp.setFixedWidth(140)
        self.btn_add_emp.clicked.connect(self.open_add_dialog)

        h_top.addWidget(lbl_search)
        h_top.addWidget(self.txt_search, 1)
        h_top.addWidget(lbl_status)
        h_top.addWidget(self.cmb_status)
        h_top.addWidget(self.btn_add_emp)

        main_layout.addWidget(top_bar)

        # Employees Table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "Employee ID", "Employee Name", "Basic Salary", "EPF Number", "Contact Number", "Status", "Actions"
        ])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(6, QHeaderView.Fixed)
        self.table.setColumnWidth(6, 300)  # Generous width so all 3 buttons are completely visible with zero truncation
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.cellDoubleClicked.connect(self._on_table_double_clicked)

        main_layout.addWidget(self.table, 1)

    def refresh_employees(self):
        search_txt = self.txt_search.text().strip()
        status = self.cmb_status.currentText()

        employees = EmployeeService.get_all_employees(status_filter=status, search=search_txt)
        self.table.setRowCount(len(employees))

        for row_idx, emp in enumerate(employees):
            emp_id = emp["id"]

            item_no = QTableWidgetItem(emp["employee_number"])
            item_no.setData(Qt.UserRole, emp_id)
            item_no.setTextAlignment(Qt.AlignCenter)

            item_name = QTableWidgetItem(emp["full_name"])
            
            basic_val = Decimal(str(emp.get("basic_salary") or 0))
            item_basic = QTableWidgetItem(format_currency(basic_val))
            item_basic.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)

            item_epf = QTableWidgetItem(emp.get("epf_member_number") or "-")
            item_epf.setTextAlignment(Qt.AlignCenter)

            item_contact = QTableWidgetItem(emp.get("contact_number") or emp.get("phone_primary") or "-")
            item_contact.setTextAlignment(Qt.AlignCenter)

            status_str = emp.get("employment_status") or "Active"
            item_status = QTableWidgetItem(status_str)
            item_status.setTextAlignment(Qt.AlignCenter)
            if status_str == "Active":
                item_status.setForeground(Qt.darkGreen)
            else:
                item_status.setForeground(Qt.darkRed)

            self.table.setItem(row_idx, 0, item_no)
            self.table.setItem(row_idx, 1, item_name)
            self.table.setItem(row_idx, 2, item_basic)
            self.table.setItem(row_idx, 3, item_epf)
            self.table.setItem(row_idx, 4, item_contact)
            self.table.setItem(row_idx, 5, item_status)

            # Actions widget - with explicit styling and minimum sizing so text is 100% visible
            action_widget = QWidget()
            h_action = QHBoxLayout(action_widget)
            h_action.setContentsMargins(4, 2, 4, 2)
            h_action.setSpacing(6)

            btn_view = QPushButton("View")
            btn_view.setFixedWidth(60)
            btn_view.setStyleSheet("""
                QPushButton {
                    background-color: #EFF6FF;
                    color: #2563EB;
                    border: 1px solid #BFDBFE;
                    border-radius: 4px;
                    padding: 3px 6px;
                    font-size: 11.5px;
                    font-weight: 600;
                    min-height: 22px;
                }
                QPushButton:hover {
                    background-color: #DBEAFE;
                }
            """)
            btn_view.clicked.connect(lambda _, eid=emp_id: self.open_detail_dialog(eid))

            btn_edit = QPushButton("Edit")
            btn_edit.setFixedWidth(60)
            btn_edit.setStyleSheet("""
                QPushButton {
                    background-color: #F8FAFC;
                    color: #475569;
                    border: 1px solid #CBD5E1;
                    border-radius: 4px;
                    padding: 3px 6px;
                    font-size: 11.5px;
                    font-weight: 600;
                    min-height: 22px;
                }
                QPushButton:hover {
                    background-color: #F1F5F9;
                }
            """)
            btn_edit.clicked.connect(lambda _, eid=emp_id: self.open_edit_dialog(eid))

            is_active = (status_str == "Active")
            toggle_text = "Deactivate" if is_active else "Activate"
            btn_toggle = QPushButton(toggle_text)
            btn_toggle.setFixedWidth(100)
            if is_active:
                btn_toggle.setStyleSheet("""
                    QPushButton {
                        background-color: #FEF2F2;
                        color: #DC2626;
                        border: 1px solid #FECACA;
                        border-radius: 4px;
                        padding: 3px 6px;
                        font-size: 11.5px;
                        font-weight: 600;
                        min-height: 22px;
                    }
                    QPushButton:hover {
                        background-color: #FEE2E2;
                    }
                """)
            else:
                btn_toggle.setStyleSheet("""
                    QPushButton {
                        background-color: #F0FDF4;
                        color: #16A34A;
                        border: 1px solid #BBF7D0;
                        border-radius: 4px;
                        padding: 3px 6px;
                        font-size: 11.5px;
                        font-weight: 600;
                        min-height: 22px;
                    }
                    QPushButton:hover {
                        background-color: #DCFCE7;
                    }
                """)
            btn_toggle.clicked.connect(lambda _, eid=emp_id, act=is_active: self.toggle_employee_status(eid, act))

            h_action.addWidget(btn_view)
            h_action.addWidget(btn_edit)
            h_action.addWidget(btn_toggle)
            self.table.setCellWidget(row_idx, 6, action_widget)

    def _on_table_double_clicked(self, row, col):
        item = self.table.item(row, 0)
        if item:
            emp_id = item.data(Qt.UserRole)
            self.open_detail_dialog(emp_id)

    def open_add_dialog(self):
        dlg = SimpleAddEditEmployeeDialog(parent=self)
        if dlg.exec() == QDialog.Accepted:
            self.refresh_employees()

    def open_edit_dialog(self, employee_id: int):
        dlg = SimpleAddEditEmployeeDialog(employee_id=employee_id, parent=self)
        if dlg.exec() == QDialog.Accepted:
            self.refresh_employees()

    def open_detail_dialog(self, employee_id: int):
        dlg = EmployeeDetailViewDialog(employee_id=employee_id, parent=self)
        dlg.exec()

    def toggle_employee_status(self, employee_id: int, current_is_active: bool):
        new_status = "Inactive" if current_is_active else "Active"
        action_word = "deactivate" if current_is_active else "activate"
        reply = QMessageBox.question(
            self,
            "Confirm Status Change",
            f"Are you sure you want to {action_word} this employee?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            DatabaseManager.execute_update(
                "UPDATE employees SET employment_status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (new_status, employee_id)
            )
            self.refresh_employees()
