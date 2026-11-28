"""
Leave Management View.
Handles leave applications, approvals, leave balances, and absence tracking.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QDialog,
    QFormLayout, QDateEdit, QDoubleSpinBox, QLineEdit
)
from PySide6.QtCore import Qt, QDate
from ...database.connection import DatabaseManager
from ...services.leave_service import LeaveService


class ApplyLeaveDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Submit Leave Application")
        self.resize(450, 300)
        v = QVBoxLayout(self)

        f = QFormLayout()
        self.cmb_emp = QComboBox()
        emps = DatabaseManager.execute_query("SELECT id, employee_number, full_name FROM employees WHERE employment_status = 'Active'")
        for e in emps:
            self.cmb_emp.addItem(f"{e['employee_number']} - {e['full_name']}", e["id"])

        self.cmb_type = QComboBox()
        lts = LeaveService.get_leave_types()
        for lt in lts:
            self.cmb_type.addItem(lt["name"], lt["id"])

        self.dt_start = QDateEdit(calendarPopup=True)
        self.dt_start.setDate(QDate.currentDate())
        self.dt_end = QDateEdit(calendarPopup=True)
        self.dt_end.setDate(QDate.currentDate())

        self.spn_days = QDoubleSpinBox()
        self.spn_days.setValue(1.0)
        self.spn_days.setSingleStep(0.5)

        self.txt_reason = QLineEdit()

        f.addRow("Employee *:", self.cmb_emp)
        f.addRow("Leave Category *:", self.cmb_type)
        f.addRow("Start Date *:", self.dt_start)
        f.addRow("End Date *:", self.dt_end)
        f.addRow("Total Days *:", self.spn_days)
        f.addRow("Reason:", self.txt_reason)
        v.addLayout(f)

        h = QHBoxLayout()
        h.addStretch()
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setObjectName("SecondaryBtn")
        btn_cancel.clicked.connect(self.reject)
        btn_submit = QPushButton("Submit Application")
        btn_submit.clicked.connect(self.submit)
        h.addWidget(btn_cancel)
        h.addWidget(btn_submit)
        v.addLayout(h)

    def submit(self):
        LeaveService.apply_leave(
            employee_id=self.cmb_emp.currentData(),
            leave_type_id=self.cmb_type.currentData(),
            start_date=self.dt_start.date().toPython(),
            end_date=self.dt_end.date().toPython(),
            total_days=self.spn_days.value(),
            reason=self.txt_reason.text().strip()
        )
        QMessageBox.information(self, "Success", "Leave application submitted successfully.")
        self.accept()


class LeaveView(QWidget):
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
        lbl_title = QLabel("Leave Management")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: 700; color: #1B365D;")
        lbl_sub = QLabel("Annual, casual, medical, maternity and no-pay leave approval workflow and balance tracking")
        lbl_sub.setStyleSheet("font-size: 12px; color: #64748B;")
        v_title.addWidget(lbl_title)
        v_title.addWidget(lbl_sub)
        h_bar.addLayout(v_title)
        h_bar.addStretch()

        btn_apply = QPushButton("+ Apply for Leave")
        btn_apply.clicked.connect(self.apply_leave)
        h_bar.addWidget(btn_apply)

        layout.addLayout(h_bar)

        # Applications Table
        lbl_app = QLabel("Leave Applications")
        lbl_app.setStyleSheet("font-size: 14px; font-weight: 700; color: #1B365D;")
        layout.addWidget(lbl_app)

        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "App ID", "Emp No", "Employee Name", "Leave Type",
            "Period", "Days", "Reason", "Status"
        ])
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        for col in [0, 1, 3, 4, 5, 6, 7]:
            self.table.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeToContents)
        layout.addWidget(self.table)

        # Approval Buttons
        b_bar = QHBoxLayout()
        btn_approve = QPushButton("✓ Approve Selected Leave")
        btn_approve.setObjectName("SuccessBtn")
        btn_approve.clicked.connect(lambda: self.set_status("Approved"))
        b_bar.addWidget(btn_approve)

        btn_reject = QPushButton("✗ Reject Selected Leave")
        btn_reject.setObjectName("DangerBtn")
        btn_reject.clicked.connect(lambda: self.set_status("Rejected"))
        b_bar.addWidget(btn_reject)
        b_bar.addStretch()

        layout.addLayout(b_bar)
        self.load_applications()

    def load_applications(self):
        apps = DatabaseManager.execute_query(
            """
            SELECT la.*, e.employee_number, e.full_name, lt.name as leave_type_name
            FROM leave_applications la
            JOIN employees e ON la.employee_id = e.id
            JOIN leave_types lt ON la.leave_type_id = lt.id
            ORDER BY la.id DESC
            """
        )
        self.table.setRowCount(0)
        for a in apps:
            row = self.table.rowCount()
            self.table.insertRow(row)

            self.table.setItem(row, 0, QTableWidgetItem(str(a["id"])))
            self.table.setItem(row, 1, QTableWidgetItem(a["employee_number"]))
            self.table.setItem(row, 2, QTableWidgetItem(a["full_name"]))
            self.table.setItem(row, 3, QTableWidgetItem(a["leave_type_name"]))
            self.table.setItem(row, 4, QTableWidgetItem(f"{a['start_date']} to {a['end_date']}"))
            self.table.setItem(row, 5, QTableWidgetItem(str(a["total_days"])))
            self.table.setItem(row, 6, QTableWidgetItem(a.get("reason") or "-"))

            lbl_st = QLabel(a["status"])
            lbl_st.setAlignment(Qt.AlignCenter)
            if a["status"] == "Approved":
                lbl_st.setObjectName("BadgeSuccess")
            elif a["status"] == "Rejected":
                lbl_st.setObjectName("BadgeDanger")
            else:
                lbl_st.setObjectName("BadgeWarning")
            self.table.setCellWidget(row, 7, lbl_st)

    def apply_leave(self):
        dlg = ApplyLeaveDialog(parent=self)
        if dlg.exec() == QDialog.Accepted:
            self.load_applications()

    def set_status(self, status: str):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Select Application", "Please select a leave application row.")
            return
        app_id = int(self.table.item(row, 0).text())
        LeaveService.approve_leave(app_id, "Administrator", status)
        QMessageBox.information(self, "Updated", f"Leave application marked as {status}.")
        self.load_applications()
