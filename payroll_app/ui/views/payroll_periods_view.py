"""
Payroll Periods Management View.
Manage custom date ranges (not restricted to calendar months),
working days divisor (default 25), grace periods, and locking states.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QMessageBox, QDialog, QFormLayout,
    QLineEdit, QDateEdit, QSpinBox, QDoubleSpinBox, QComboBox
)
from PySide6.QtCore import Qt, QDate
from ...database.connection import DatabaseManager
from ...services.payroll_service import PayrollService


class PeriodDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Create Custom Payroll Period")
        self.resize(460, 380)
        self.init_ui()

    def init_ui(self):
        v = QVBoxLayout(self)
        f = QFormLayout()

        self.txt_name = QLineEdit("May - June 2026 Payroll")
        self.dt_start = QDateEdit(calendarPopup=True)
        self.dt_start.setDate(QDate(2026, 5, 10))
        self.dt_end = QDateEdit(calendarPopup=True)
        self.dt_end.setDate(QDate(2026, 6, 10))

        self.spn_divisor = QSpinBox()
        self.spn_divisor.setValue(25)
        self.spn_divisor.setSuffix(" days")

        self.spn_hours = QDoubleSpinBox()
        self.spn_hours.setValue(8.0)
        self.spn_hours.setSuffix(" hrs")

        self.spn_ot = QDoubleSpinBox()
        self.spn_ot.setValue(1.5)

        self.spn_late = QDoubleSpinBox()
        self.spn_late.setValue(1.0)

        self.spn_grace = QSpinBox()
        self.spn_grace.setValue(5)
        self.spn_grace.setSuffix(" min")

        self.cmb_proration = QComboBox()
        self.cmb_proration.addItem("Fixed Divisor (25 Days)", "fixed_divisor")
        self.cmb_proration.addItem("Actual Calendar Days", "actual_calendar_days")
        self.cmb_proration.addItem("Actual Working Days", "actual_working_days")

        f.addRow("Period Name *:", self.txt_name)
        f.addRow("Start Date *:", self.dt_start)
        f.addRow("End Date *:", self.dt_end)
        f.addRow("Working Days Divisor:", self.spn_divisor)
        f.addRow("Standard Daily Hours:", self.spn_hours)
        f.addRow("Overtime Multiplier:", self.spn_ot)
        f.addRow("Late Multiplier:", self.spn_late)
        f.addRow("Grace Period:", self.spn_grace)
        f.addRow("Proration Method:", self.cmb_proration)
        v.addLayout(f)

        h = QHBoxLayout()
        h.addStretch()
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setObjectName("SecondaryBtn")
        btn_cancel.clicked.connect(self.reject)
        btn_create = QPushButton("Create Period")
        btn_create.clicked.connect(self.save)
        h.addWidget(btn_cancel)
        h.addWidget(btn_create)
        v.addLayout(h)

    def save(self):
        name = self.txt_name.text().strip()
        if not name:
            QMessageBox.warning(self, "Validation", "Please enter a period name.")
            return

        PayrollService.create_payroll_period(
            name=name,
            start_date=self.dt_start.date().toPython(),
            end_date=self.dt_end.date().toPython(),
            working_days_divisor=self.spn_divisor.value(),
            standard_hours=self.spn_hours.value(),
            ot_multiplier=self.spn_ot.value(),
            late_multiplier=self.spn_late.value(),
            grace_period_minutes=self.spn_grace.value(),
            proration_method=self.cmb_proration.currentData()
        )
        QMessageBox.information(self, "Success", "Payroll period created successfully.")
        self.accept()


class PayrollPeriodsView(QWidget):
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
        lbl_title = QLabel("Payroll Period Management")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: 700; color: #1B365D;")
        lbl_sub = QLabel("Flexible custom date ranges, working days divisors (25 default), and period locking")
        lbl_sub.setStyleSheet("font-size: 12px; color: #64748B;")
        v_title.addWidget(lbl_title)
        v_title.addWidget(lbl_sub)
        h_bar.addLayout(v_title)
        h_bar.addStretch()

        btn_new_period = QPushButton("+ Create Custom Period")
        btn_new_period.clicked.connect(self.add_period)
        h_bar.addWidget(btn_new_period)

        layout.addLayout(h_bar)

        # Periods Table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "ID", "Period Name", "Start Date", "End Date",
            "Divisor", "Std Hours", "Proration", "Status"
        ])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        for col in [0, 2, 3, 4, 5, 6, 7]:
            self.table.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeToContents)
        layout.addWidget(self.table)

        self.load_periods()

    def load_periods(self):
        periods = PayrollService.get_payroll_periods()
        self.table.setRowCount(0)
        for p in periods:
            row = self.table.rowCount()
            self.table.insertRow(row)

            self.table.setItem(row, 0, QTableWidgetItem(str(p["id"])))
            self.table.setItem(row, 1, QTableWidgetItem(p["name"]))
            self.table.setItem(row, 2, QTableWidgetItem(p["start_date"]))
            self.table.setItem(row, 3, QTableWidgetItem(p["end_date"]))
            self.table.setItem(row, 4, QTableWidgetItem(f"{p['working_days_divisor']} days"))
            self.table.setItem(row, 5, QTableWidgetItem(f"{p['standard_working_hours']} hrs"))
            self.table.setItem(row, 6, QTableWidgetItem(p.get("proration_method", "fixed_divisor")))

            lbl_st = QLabel(p["status"])
            lbl_st.setAlignment(Qt.AlignCenter)
            lbl_st.setObjectName("BadgeSuccess" if p["is_locked"] else "BadgeWarning")
            self.table.setCellWidget(row, 7, lbl_st)

    def add_period(self):
        dlg = PeriodDialog(parent=self)
        if dlg.exec() == QDialog.Accepted:
            self.load_periods()
