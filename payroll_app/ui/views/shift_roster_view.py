"""
Shift & Roster Management View.
Configure work shifts (Day, Morning, Evening, Night/Overnight),
working hours, break durations, grace periods, OT rules, and employee rosters.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QMessageBox, QDialog, QFormLayout,
    QLineEdit, QTimeEdit, QSpinBox, QDoubleSpinBox, QCheckBox
)
from PySide6.QtCore import Qt, QTime
from ...database.connection import DatabaseManager


class ShiftDialog(QDialog):
    def __init__(self, shift_id: int = None, parent=None):
        super().__init__(parent)
        self.shift_id = shift_id
        self.setWindowTitle("Create Shift" if not shift_id else "Edit Shift")
        self.resize(420, 360)
        self.init_ui()

    def init_ui(self):
        v = QVBoxLayout(self)
        f = QFormLayout()

        self.txt_name = QLineEdit()
        self.tm_start = QTimeEdit()
        self.tm_start.setTime(QTime(8, 0))
        self.tm_end = QTimeEdit()
        self.tm_end.setTime(QTime(17, 0))

        self.spn_break = QSpinBox()
        self.spn_break.setValue(60)
        self.spn_break.setSuffix(" min")

        self.spn_paid_hours = QDoubleSpinBox()
        self.spn_paid_hours.setValue(8.0)
        self.spn_paid_hours.setSuffix(" hrs")

        self.spn_grace = QSpinBox()
        self.spn_grace.setValue(5)
        self.spn_grace.setSuffix(" min")

        self.spn_ot_mult = QDoubleSpinBox()
        self.spn_ot_mult.setValue(1.5)

        self.chk_overnight = QCheckBox("Overnight Shift (Ends next calendar day)")

        f.addRow("Shift Name *:", self.txt_name)
        f.addRow("Shift Start Time *:", self.tm_start)
        f.addRow("Shift End Time *:", self.tm_end)
        f.addRow("Break Duration:", self.spn_break)
        f.addRow("Paid Working Hours:", self.spn_paid_hours)
        f.addRow("Late Grace Period:", self.spn_grace)
        f.addRow("Overtime Multiplier:", self.spn_ot_mult)
        f.addRow("", self.chk_overnight)
        v.addLayout(f)

        h = QHBoxLayout()
        h.addStretch()
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setObjectName("SecondaryBtn")
        btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("Save Shift")
        btn_save.clicked.connect(self.save)
        h.addWidget(btn_cancel)
        h.addWidget(btn_save)
        v.addLayout(h)

    def save(self):
        name = self.txt_name.text().strip()
        if not name:
            QMessageBox.warning(self, "Validation", "Please enter a shift name.")
            return

        sql = """
            INSERT INTO shifts (
                name, start_time, end_time, break_duration_minutes, paid_working_hours,
                ot_start_time, grace_period_minutes, ot_multiplier, is_overnight
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        params = (
            name,
            self.tm_start.time().toString("HH:mm"),
            self.tm_end.time().toString("HH:mm"),
            self.spn_break.value(),
            self.spn_paid_hours.value(),
            self.tm_end.time().toString("HH:mm"),
            self.spn_grace.value(),
            self.spn_ot_mult.value(),
            1 if self.chk_overnight.isChecked() else 0
        )
        DatabaseManager.execute_insert(sql, params)
        QMessageBox.information(self, "Success", "Shift created successfully.")
        self.accept()


class ShiftRosterView(QWidget):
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
        lbl_title = QLabel("Shift & Roster Management")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: 700; color: #1B365D;")
        lbl_sub = QLabel("Configurable operational shifts, overnight schedules, break times, and OT multipliers")
        lbl_sub.setStyleSheet("font-size: 12px; color: #64748B;")
        v_title.addWidget(lbl_title)
        v_title.addWidget(lbl_sub)
        h_bar.addLayout(v_title)
        h_bar.addStretch()

        btn_add = QPushButton("+ Add Work Shift")
        btn_add.clicked.connect(self.add_shift)
        h_bar.addWidget(btn_add)

        layout.addLayout(h_bar)

        # Shift Table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "Shift ID", "Shift Name", "Start Time", "End Time",
            "Break", "Paid Hours", "Grace Period", "Overnight"
        ])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        for col in [0, 2, 3, 4, 5, 6, 7]:
            self.table.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeToContents)
        layout.addWidget(self.table)

        self.load_shifts()

    def load_shifts(self):
        shifts = DatabaseManager.execute_query("SELECT * FROM shifts ORDER BY id ASC")
        self.table.setRowCount(0)
        for s in shifts:
            row = self.table.rowCount()
            self.table.insertRow(row)

            self.table.setItem(row, 0, QTableWidgetItem(str(s["id"])))
            self.table.setItem(row, 1, QTableWidgetItem(s["name"]))
            self.table.setItem(row, 2, QTableWidgetItem(s["start_time"]))
            self.table.setItem(row, 3, QTableWidgetItem(s["end_time"]))
            self.table.setItem(row, 4, QTableWidgetItem(f"{s['break_duration_minutes']} min"))
            self.table.setItem(row, 5, QTableWidgetItem(f"{s['paid_working_hours']} hrs"))
            self.table.setItem(row, 6, QTableWidgetItem(f"{s['grace_period_minutes']} min"))

            lbl_on = QLabel("YES" if s["is_overnight"] else "NO")
            lbl_on.setAlignment(Qt.AlignCenter)
            lbl_on.setObjectName("BadgeWarning" if s["is_overnight"] else "BadgeSuccess")
            self.table.setCellWidget(row, 7, lbl_on)

    def add_shift(self):
        dlg = ShiftDialog(parent=self)
        if dlg.exec() == QDialog.Accepted:
            self.load_shifts()
