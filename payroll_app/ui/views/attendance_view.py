"""
Attendance and Shift Management View.
Allows manual daily IN/OUT logging, bulk attendance marking, automatic
late and overtime calculations, status tracking, and missing punch alerts.
"""

from datetime import date
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QDateEdit,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QDialog, QFormLayout, QTimeEdit, QLineEdit, QFileDialog
)
from PySide6.QtCore import Qt, QDate, QTime
from ...database.connection import DatabaseManager
from ...services.attendance_service import AttendanceService


class BulkAttendanceDialog(QDialog):
    """Mark all active employees Present or with a specific status."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Bulk Attendance Entry")
        self.resize(400, 250)
        v = QVBoxLayout(self)

        f = QFormLayout()
        self.dt_date = QDateEdit(calendarPopup=True)
        self.dt_date.setDate(QDate.currentDate())
        self.cmb_status = QComboBox()
        self.cmb_status.addItems(["Present", "Absent", "Holiday", "Poya Day", "Public Holiday", "Weekend"])
        self.tm_in = QTimeEdit()
        self.tm_in.setTime(QTime(8, 0))
        self.tm_out = QTimeEdit()
        self.tm_out.setTime(QTime(17, 0))

        f.addRow("Date *:", self.dt_date)
        f.addRow("Attendance Status *:", self.cmb_status)
        f.addRow("Actual IN (if Present):", self.tm_in)
        f.addRow("Actual OUT (if Present):", self.tm_out)
        v.addLayout(f)

        h = QHBoxLayout()
        h.addStretch()
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setObjectName("SecondaryBtn")
        btn_cancel.clicked.connect(self.reject)
        btn_apply = QPushButton("Apply to All Active Employees")
        btn_apply.clicked.connect(self.apply_bulk)
        h.addWidget(btn_cancel)
        h.addWidget(btn_apply)
        v.addLayout(h)

    def apply_bulk(self):
        sel_date = self.dt_date.date().toPython()
        status = self.cmb_status.currentText()
        act_in = self.tm_in.time().toString("HH:mm") if status == "Present" else None
        act_out = self.tm_out.time().toString("HH:mm") if status == "Present" else None

        employees = DatabaseManager.execute_query("SELECT id FROM employees WHERE employment_status = 'Active'")
        records = []
        for emp in employees:
            records.append({
                "employee_id": emp["id"],
                "attendance_date": sel_date,
                "actual_in": act_in,
                "actual_out": act_out,
                "status": status,
                "remarks": "Bulk entry"
            })
        AttendanceService.bulk_record_attendance(records)
        QMessageBox.information(self, "Success", f"Recorded attendance for {len(records)} employees.")
        self.accept()


class AttendanceView(QWidget):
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
        lbl_title = QLabel("Attendance Management")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: 700; color: #1B365D;")
        lbl_sub = QLabel("Daily IN/OUT tracking, shift grace period matching, automated late and overtime computation")
        lbl_sub.setStyleSheet("font-size: 12px; color: #64748B;")
        v_title.addWidget(lbl_title)
        v_title.addWidget(lbl_sub)
        h_bar.addLayout(v_title)
        h_bar.addStretch()

        btn_bulk = QPushButton("Bulk Attendance Entry")
        btn_bulk.clicked.connect(self.bulk_entry)
        h_bar.addWidget(btn_bulk)

        btn_alerts = QPushButton("Check Missing Attendance")
        btn_alerts.setObjectName("SecondaryBtn")
        btn_alerts.clicked.connect(self.check_missing)
        h_bar.addWidget(btn_alerts)

        layout.addLayout(h_bar)

        # Filter Controls
        f_bar = QHBoxLayout()
        f_bar.addWidget(QLabel("Select Date:"))
        self.dt_picker = QDateEdit(calendarPopup=True)
        self.dt_picker.setDate(QDate.currentDate())
        self.dt_picker.dateChanged.connect(self.load_daily_attendance)
        f_bar.addWidget(self.dt_picker)

        f_bar.addWidget(QLabel("Department:"))
        self.cmb_dept = QComboBox()
        self.cmb_dept.addItem("All Departments", None)
        depts = DatabaseManager.execute_query("SELECT id, name FROM departments")
        for d in depts:
            self.cmb_dept.addItem(d["name"], d["id"])
        self.cmb_dept.currentIndexChanged.connect(self.load_daily_attendance)
        f_bar.addWidget(self.cmb_dept)
        f_bar.addStretch()

        btn_save_all = QPushButton("💾 Save Attendance Changes")
        btn_save_all.setObjectName("SuccessBtn")
        btn_save_all.clicked.connect(self.save_table_changes)
        f_bar.addWidget(btn_save_all)

        layout.addLayout(f_bar)

        # Attendance Table
        self.table = QTableWidget()
        self.table.setColumnCount(11)
        self.table.setHorizontalHeaderLabels([
            "Emp ID", "Emp No", "Full Name", "Shift", "Actual IN (HH:MM)",
            "Actual OUT (HH:MM)", "Working Hours", "Late (Min)", "OT (Min)", "Status", "Remarks"
        ])
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        for col in [0, 1, 3, 4, 5, 6, 7, 8, 9, 10]:
            self.table.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeToContents)
        layout.addWidget(self.table)

        self.load_daily_attendance()

    def load_daily_attendance(self):
        sel_date = self.dt_picker.date().toPython()
        dept_id = self.cmb_dept.currentData()
        records = AttendanceService.get_daily_attendance(sel_date, department_id=dept_id)

        self.table.setRowCount(0)
        for r in records:
            row = self.table.rowCount()
            self.table.insertRow(row)

            # Columns
            self.table.setItem(row, 0, QTableWidgetItem(str(r["employee_id"])))
            self.table.setItem(row, 1, QTableWidgetItem(r["employee_number"]))
            self.table.setItem(row, 2, QTableWidgetItem(r["full_name"]))
            self.table.setItem(row, 3, QTableWidgetItem(r["default_shift_name"] or "Day Shift"))

            # IN / OUT inputs
            in_val = r["actual_in"] or ""
            out_val = r["actual_out"] or ""
            self.table.setItem(row, 4, QTableWidgetItem(in_val))
            self.table.setItem(row, 5, QTableWidgetItem(out_val))

            # Computed fields
            self.table.setItem(row, 6, QTableWidgetItem(str(r.get("working_hours", 0.0))))
            self.table.setItem(row, 7, QTableWidgetItem(str(r.get("late_minutes", 0))))
            self.table.setItem(row, 8, QTableWidgetItem(str(r.get("ot_minutes", 0))))

            # Status dropdown in table
            cmb_st = QComboBox()
            cmb_st.addItems(["Present", "Absent", "Half Day", "Annual Leave", "Casual Leave", "Medical Leave", "No Pay Leave", "Holiday", "Poya Day", "Public Holiday", "Weekend"])
            cmb_st.setCurrentText(r.get("status", "Present"))
            self.table.setCellWidget(row, 9, cmb_st)

            self.table.setItem(row, 10, QTableWidgetItem(r.get("remarks") or ""))

    def save_table_changes(self):
        sel_date = self.dt_picker.date().toPython()
        saved_count = 0
        for row in range(self.table.rowCount()):
            emp_id = int(self.table.item(row, 0).text())
            in_str = self.table.item(row, 4).text().strip() or None
            out_str = self.table.item(row, 5).text().strip() or None
            cmb_st = self.table.cellWidget(row, 9)
            status = cmb_st.currentText() if cmb_st else "Present"
            remarks = self.table.item(row, 10).text().strip()

            AttendanceService.record_attendance(
                employee_id=emp_id,
                attendance_date=sel_date,
                shift_id=1,
                actual_in_str=in_str,
                actual_out_str=out_str,
                status=status,
                remarks=remarks
            )
            saved_count += 1

        QMessageBox.information(self, "Saved", f"Updated attendance for {saved_count} employees on {sel_date}.")
        self.load_daily_attendance()

    def bulk_entry(self):
        dlg = BulkAttendanceDialog(parent=self)
        if dlg.exec() == QDialog.Accepted:
            self.load_daily_attendance()

    def check_missing(self):
        sel_date = self.dt_picker.date().toPython()
        missing = AttendanceService.get_missing_attendance_alerts(sel_date, sel_date)
        if not missing:
            QMessageBox.information(self, "Attendance Check", "All active employees have attendance logged for this date!")
        else:
            names = ", ".join([f"{m['employee_number']} ({m['full_name']})" for m in missing])
            QMessageBox.warning(self, "Missing Attendance", f"Missing attendance on {sel_date} for:\n\n{names}")
