"""
Streamlined Attendance System for Sri Lankan Payroll Management System.
Designed for 20-25 employees with fast entry, auto late/OT calculation,
daily navigation, status colors, and monthly attendance viewing.
"""

from datetime import date, datetime, timedelta
from typing import Optional
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QDateEdit,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QDialog, QFrame
)
from PySide6.QtCore import Qt, QDate
from ...database.connection import DatabaseManager
from ...services.attendance_service import AttendanceService


class MonthlyAttendanceDialog(QDialog):
    """View monthly attendance summary for all employees."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Monthly Attendance Summary")
        self.resize(860, 520)
        self.init_ui()
        self.load_summary()

    def init_ui(self):
        v = QVBoxLayout(self)
        v.setContentsMargins(20, 20, 20, 20)
        v.setSpacing(14)

        # Header bar with month selection
        h_ctrl = QHBoxLayout()
        lbl_title = QLabel("Monthly Attendance Summary")
        lbl_title.setObjectName("SectionTitle")
        h_ctrl.addWidget(lbl_title)
        h_ctrl.addStretch()

        lbl_m = QLabel("Month:")
        lbl_m.setStyleSheet("font-weight: 600; color: #1E293B;")
        today = date.today()
        self.cmb_month = QComboBox()
        self.cmb_month.setMinimumHeight(30)
        for m in range(1, 13):
            self.cmb_month.addItem(f"{today.year} - Month {m:02d}", (today.year, m))
        self.cmb_month.setCurrentIndex(today.month - 1)
        self.cmb_month.currentIndexChanged.connect(self.load_summary)

        h_ctrl.addWidget(lbl_m)
        h_ctrl.addWidget(self.cmb_month)
        v.addLayout(h_ctrl)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "Employee ID", "Employee Name", "Days Present", "Days Absent", "Total Late (Mins)", "Total OT (Hours)"
        ])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeToContents)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        v.addWidget(self.table)

        btn_close = QPushButton("Close")
        btn_close.setObjectName("SecondaryBtn")
        btn_close.setFixedWidth(100)
        btn_close.clicked.connect(self.accept)
        v.addWidget(btn_close, alignment=Qt.AlignRight)

    def load_summary(self):
        year, month = self.cmb_month.currentData()
        start_d = date(year, month, 1)
        if month == 12:
            end_d = date(year + 1, 1, 1) - timedelta(days=1)
        else:
            end_d = date(year, month + 1, 1) - timedelta(days=1)

        sql = """
            SELECT
                e.employee_number,
                e.full_name,
                SUM(CASE WHEN a.attendance_status IN ('Present', 'Late') THEN 1 ELSE 0 END) as days_present,
                SUM(CASE WHEN a.attendance_status = 'Absent' THEN 1 ELSE 0 END) as days_absent,
                COALESCE(SUM(a.late_minutes), 0) as total_late,
                COALESCE(SUM(a.ot_minutes), 0) as total_ot
            FROM employees e
            LEFT JOIN attendance a ON e.id = a.employee_id AND a.attendance_date BETWEEN ? AND ?
            WHERE e.employment_status = 'Active'
            GROUP BY e.id
            ORDER BY e.employee_number ASC
        """
        rows = DatabaseManager.execute_query(sql, (str(start_d), str(end_d)))
        self.table.setRowCount(len(rows))

        for r_idx, r in enumerate(rows):
            ot_hours = round(r["total_ot"] / 60.0, 1)
            item0 = QTableWidgetItem(r["employee_number"])
            item0.setTextAlignment(Qt.AlignCenter)
            item1 = QTableWidgetItem(r["full_name"])
            item2 = QTableWidgetItem(str(r["days_present"] or 0))
            item2.setTextAlignment(Qt.AlignCenter)
            item3 = QTableWidgetItem(str(r["days_absent"] or 0))
            item3.setTextAlignment(Qt.AlignCenter)
            item4 = QTableWidgetItem(str(r["total_late"] or 0))
            item4.setTextAlignment(Qt.AlignCenter)
            item5 = QTableWidgetItem(str(ot_hours))
            item5.setTextAlignment(Qt.AlignCenter)

            self.table.setItem(r_idx, 0, item0)
            self.table.setItem(r_idx, 1, item1)
            self.table.setItem(r_idx, 2, item2)
            self.table.setItem(r_idx, 3, item3)
            self.table.setItem(r_idx, 4, item4)
            self.table.setItem(r_idx, 5, item5)


class AttendanceView(QWidget):
    """
    Main Attendance Section.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.is_loading = False
        self.init_ui()
        self.load_attendance_for_date()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 20, 24, 20)
        main_layout.setSpacing(14)

        # Title
        lbl_head = QLabel("ATTENDANCE MANAGEMENT")
        lbl_head.setObjectName("MainPageTitle")
        main_layout.addWidget(lbl_head)

        # ----------------------------------------------------
        # Top Control Area: Date Selector + Clean Navigation
        # ----------------------------------------------------
        top_frame = QFrame()
        top_frame.setObjectName("CardWidget")
        v_top = QVBoxLayout(top_frame)
        v_top.setContentsMargins(16, 12, 16, 12)
        v_top.setSpacing(10)

        h_ctrl = QHBoxLayout()
        h_ctrl.setSpacing(10)

        lbl_date = QLabel("Select Date:")
        lbl_date.setStyleSheet("font-weight: 600; color: #1E293B;")
        self.dt_picker = QDateEdit(calendarPopup=True)
        self.dt_picker.setDate(QDate.currentDate())
        self.dt_picker.setDisplayFormat("yyyy-MM-dd (ddd)")
        self.dt_picker.setFixedWidth(160)
        self.dt_picker.setMinimumHeight(32)
        self.dt_picker.dateChanged.connect(self.on_date_changed)

        btn_today = QPushButton("Today")
        btn_today.setObjectName("SecondaryBtn")
        btn_today.setMinimumHeight(32)
        btn_today.clicked.connect(lambda: self.dt_picker.setDate(QDate.currentDate()))

        btn_prev = QPushButton("Previous Day")
        btn_prev.setObjectName("SecondaryBtn")
        btn_prev.setMinimumHeight(32)
        btn_prev.clicked.connect(self.prev_day)

        btn_next = QPushButton("Next Day")
        btn_next.setObjectName("SecondaryBtn")
        btn_next.setMinimumHeight(32)
        btn_next.clicked.connect(self.next_day)

        h_ctrl.addWidget(lbl_date)
        h_ctrl.addWidget(self.dt_picker)
        h_ctrl.addWidget(btn_today)
        h_ctrl.addWidget(btn_prev)
        h_ctrl.addWidget(btn_next)
        h_ctrl.addStretch()

        btn_fast_fill = QPushButton("Fast Fill: All Present")
        btn_fast_fill.setObjectName("SecondaryBtn")
        btn_fast_fill.setMinimumHeight(32)
        btn_fast_fill.clicked.connect(self.fast_fill_all_present)

        self.btn_save = QPushButton("Save Attendance")
        self.btn_save.setObjectName("PrimaryBtn")
        self.btn_save.setMinimumHeight(32)
        self.btn_save.clicked.connect(self.save_attendance)

        btn_monthly = QPushButton("View Monthly Summary")
        btn_monthly.setObjectName("SecondaryBtn")
        btn_monthly.setMinimumHeight(32)
        btn_monthly.clicked.connect(self.open_monthly_summary)

        h_ctrl.addWidget(btn_fast_fill)
        h_ctrl.addWidget(self.btn_save)
        h_ctrl.addWidget(btn_monthly)
        v_top.addLayout(h_ctrl)

        main_layout.addWidget(top_frame)

        # ----------------------------------------------------
        # Single Editable Table
        # Columns:
        # - Employee (ID & Name)
        # - Scheduled IN
        # - Actual IN
        # - Scheduled OUT
        # - Actual OUT
        # - Late (Min)
        # - OT (Min)
        # - Status (Present, Late, Absent, Leave, Holiday)
        # ----------------------------------------------------
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "Employee", "Scheduled IN", "Actual IN", "Scheduled OUT", "Actual OUT",
            "Late (Min)", "OT (Min)", "Status"
        ])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(6, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(7, QHeaderView.ResizeToContents)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.cellChanged.connect(self.on_table_cell_changed)

        main_layout.addWidget(self.table, 1)

    def prev_day(self):
        cur = self.dt_picker.date()
        self.dt_picker.setDate(cur.addDays(-1))

    def next_day(self):
        cur = self.dt_picker.date()
        self.dt_picker.setDate(cur.addDays(1))

    def on_date_changed(self):
        self.load_attendance_for_date()

    def load_attendance_for_date(self):
        self.is_loading = True
        sel_date = self.dt_picker.date().toPython()
        records = AttendanceService.get_daily_attendance(sel_date)

        self.table.setRowCount(len(records))

        for row_idx, r in enumerate(records):
            emp_id = r["employee_id"]
            emp_display = f"{r['employee_number']} - {r['full_name']}"

            item_emp = QTableWidgetItem(emp_display)
            item_emp.setFlags(item_emp.flags() & ~Qt.ItemIsEditable)
            item_emp.setData(Qt.UserRole, emp_id)

            sched_in = r.get("scheduled_in") or r.get("default_start_time") or "08:30"
            item_sin = QTableWidgetItem(sched_in)
            item_sin.setFlags(item_sin.flags() & ~Qt.ItemIsEditable)
            item_sin.setTextAlignment(Qt.AlignCenter)

            act_in = r.get("actual_in") or ""
            item_ain = QTableWidgetItem(act_in)
            item_ain.setTextAlignment(Qt.AlignCenter)

            sched_out = r.get("scheduled_out") or r.get("default_end_time") or "17:00"
            item_sout = QTableWidgetItem(sched_out)
            item_sout.setFlags(item_sout.flags() & ~Qt.ItemIsEditable)
            item_sout.setTextAlignment(Qt.AlignCenter)

            act_out = r.get("actual_out") or ""
            item_aout = QTableWidgetItem(act_out)
            item_aout.setTextAlignment(Qt.AlignCenter)

            late_mins = r.get("late_minutes") or 0
            item_late = QTableWidgetItem(str(late_mins))
            item_late.setFlags(item_late.flags() & ~Qt.ItemIsEditable)
            item_late.setTextAlignment(Qt.AlignCenter)

            ot_mins = r.get("ot_minutes") or 0
            item_ot = QTableWidgetItem(str(ot_mins))
            item_ot.setFlags(item_ot.flags() & ~Qt.ItemIsEditable)
            item_ot.setTextAlignment(Qt.AlignCenter)

            status = r.get("status") or "Present"
            item_status = QTableWidgetItem(status)
            item_status.setTextAlignment(Qt.AlignCenter)
            self._apply_status_color(item_status, status)

            self.table.setItem(row_idx, 0, item_emp)
            self.table.setItem(row_idx, 1, item_sin)
            self.table.setItem(row_idx, 2, item_ain)
            self.table.setItem(row_idx, 3, item_sout)
            self.table.setItem(row_idx, 4, item_aout)
            self.table.setItem(row_idx, 5, item_late)
            self.table.setItem(row_idx, 6, item_ot)
            self.table.setItem(row_idx, 7, item_status)

        self.is_loading = False

    def _apply_status_color(self, item: QTableWidgetItem, status: str):
        if status == "Present":
            item.setForeground(Qt.darkGreen)
        elif status == "Late":
            item.setForeground(Qt.darkYellow)
        elif status == "Absent":
            item.setForeground(Qt.darkRed)
        elif status == "Leave":
            item.setForeground(Qt.darkBlue)
        else:
            item.setForeground(Qt.gray)

    def on_table_cell_changed(self, row, col):
        if self.is_loading:
            return

        if col in (2, 4, 7):
            self.recalc_row(row)

    def recalc_row(self, row: int):
        sin_item = self.table.item(row, 1)
        ain_item = self.table.item(row, 2)
        sout_item = self.table.item(row, 3)
        aout_item = self.table.item(row, 4)
        status_item = self.table.item(row, 7)

        sched_in = sin_item.text().strip() if sin_item else "08:30"
        actual_in = ain_item.text().strip() if ain_item else ""
        sched_out = sout_item.text().strip() if sout_item else "17:00"
        actual_out = aout_item.text().strip() if aout_item else ""
        status = status_item.text().strip() if status_item else "Present"

        if status == "Absent":
            self.is_loading = True
            self.table.item(row, 5).setText("0")
            self.table.item(row, 6).setText("0")
            self._apply_status_color(status_item, "Absent")
            self.is_loading = False
            return

        late_min = 0
        ot_min = 0

        # Calculate late
        if actual_in and sched_in:
            try:
                t_sched = datetime.strptime(sched_in, "%H:%M")
                t_act = datetime.strptime(actual_in, "%H:%M")
                diff_sec = (t_act - t_sched).total_seconds()
                if diff_sec > (5 * 60):
                    late_min = int(diff_sec // 60)
            except Exception:
                pass

        # Calculate OT
        if actual_out and sched_out:
            try:
                t_sched_out = datetime.strptime(sched_out, "%H:%M")
                t_act_out = datetime.strptime(actual_out, "%H:%M")
                diff_sec = (t_act_out - t_sched_out).total_seconds()
                if diff_sec > 0:
                    ot_min = int(diff_sec // 60)
            except Exception:
                pass

        new_status = status
        if late_min > 0 and status == "Present":
            new_status = "Late"
        elif late_min == 0 and status == "Late":
            new_status = "Present"

        self.is_loading = True
        self.table.item(row, 5).setText(str(late_min))
        self.table.item(row, 6).setText(str(ot_min))
        status_item.setText(new_status)
        self._apply_status_color(status_item, new_status)
        self.is_loading = False

    def fast_fill_all_present(self):
        """Quickly fill standard 08:30 to 17:00 punches for all employees."""
        self.is_loading = True
        for row in range(self.table.rowCount()):
            sched_in = self.table.item(row, 1).text().strip() or "08:30"
            sched_out = self.table.item(row, 3).text().strip() or "17:00"

            self.table.item(row, 2).setText(sched_in)
            self.table.item(row, 4).setText(sched_out)
            self.table.item(row, 5).setText("0")
            self.table.item(row, 6).setText("0")
            status_item = self.table.item(row, 7)
            status_item.setText("Present")
            self._apply_status_color(status_item, "Present")
        self.is_loading = False
        QMessageBox.information(self, "Fast Fill Complete", "All employees filled with standard hours.\nClick [Save Attendance] to save.")

    def save_attendance(self):
        sel_date = self.dt_picker.date().toPython()
        records = []

        for row in range(self.table.rowCount()):
            emp_id = self.table.item(row, 0).data(Qt.UserRole)
            sched_in = self.table.item(row, 1).text().strip()
            actual_in = self.table.item(row, 2).text().strip() or None
            sched_out = self.table.item(row, 3).text().strip()
            actual_out = self.table.item(row, 4).text().strip() or None
            late_min = int(self.table.item(row, 5).text().strip() or 0)
            ot_min = int(self.table.item(row, 6).text().strip() or 0)
            status = self.table.item(row, 7).text().strip()

            records.append({
                "employee_id": emp_id,
                "attendance_date": sel_date,
                "scheduled_in": sched_in,
                "actual_in": actual_in,
                "scheduled_out": sched_out,
                "actual_out": actual_out,
                "late_minutes": late_min,
                "ot_minutes": ot_min,
                "status": status,
                "remarks": "Desktop entry"
            })

        try:
            AttendanceService.bulk_record_attendance(records)
            QMessageBox.information(self, "Saved", f"Attendance for {len(records)} employees saved successfully!")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save attendance:\n{str(e)}")

    def open_monthly_summary(self):
        dlg = MonthlyAttendanceDialog(parent=self)
        dlg.exec()
