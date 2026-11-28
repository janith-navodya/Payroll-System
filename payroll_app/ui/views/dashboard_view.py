"""
Clean and Simple Dashboard View for Sri Lankan Payroll Management System.
Designed for non-technical office staff managing 20-25 employees.
"""

from datetime import date
from decimal import Decimal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton,
    QFrame, QScrollArea, QTableWidget, QTableWidgetItem, QHeaderView
)
from PySide6.QtCore import Qt, Signal
from ...core.config import format_currency
from ...database.connection import DatabaseManager


class DashboardView(QWidget):
    navigate_to_page = Signal(int)
    request_add_employee = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        self.refresh_data()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(20)

        # Scroll Area for responsiveness on all resolutions
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("background: transparent;")

        container = QWidget()
        self.content_layout = QVBoxLayout(container)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(20)

        # ----------------------------------------------------
        # TOP HEADER: System Title & Current Payroll Period
        # ----------------------------------------------------
        header_card = QFrame()
        header_card.setObjectName("CardWidget")
        header_layout = QHBoxLayout(header_card)
        header_layout.setContentsMargins(20, 16, 20, 16)

        v_head = QVBoxLayout()
        v_head.setSpacing(4)
        lbl_app = QLabel("PAYROLL MANAGEMENT SYSTEM")
        lbl_app.setObjectName("MainPageTitle")

        self.lbl_period = QLabel("Current Payroll Period: Loading...")
        self.lbl_period.setObjectName("HeaderSubtitle")
        self.lbl_period.setStyleSheet("font-size: 13.5px; font-weight: 600; color: #2563EB;")

        v_head.addWidget(lbl_app)
        v_head.addWidget(self.lbl_period)
        header_layout.addLayout(v_head)
        header_layout.addStretch()

        btn_refresh = QPushButton("↻ Refresh")
        btn_refresh.setObjectName("SecondaryBtn")
        btn_refresh.setFixedWidth(110)
        btn_refresh.clicked.connect(self.refresh_data)
        header_layout.addWidget(btn_refresh)

        self.content_layout.addWidget(header_card)

        # ----------------------------------------------------
        # 4 SUMMARY CARDS
        # 1. Total Employees
        # 2. Today's Present Employees
        # 3. Current Month Basic Salary
        # 4. Estimated Net Salary
        # ----------------------------------------------------
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(16)

        self.card_total_emp, self.val_total_emp, self.sub_total_emp = self._create_card("TOTAL EMPLOYEES", "0", "Active staff")
        self.card_present, self.val_present, self.sub_present = self._create_card("TODAY'S PRESENT", "0", "Punched in today")
        self.card_basic, self.val_basic, self.sub_basic = self._create_card("MONTH BASIC SALARY", "Rs. 0.00", "Total active payroll")
        self.card_net, self.val_net, self.sub_net = self._create_card("ESTIMATED NET SALARY", "Rs. 0.00", "Payable this period")

        cards_layout.addWidget(self.card_total_emp)
        cards_layout.addWidget(self.card_present)
        cards_layout.addWidget(self.card_basic)
        cards_layout.addWidget(self.card_net)
        self.content_layout.addLayout(cards_layout)

        # ----------------------------------------------------
        # QUICK ACTIONS
        # - Add Employee
        # - Mark Attendance
        # - Calculate Salary
        # - Export Salary Sheet
        # ----------------------------------------------------
        quick_card = QFrame()
        quick_card.setObjectName("CardWidget")
        v_quick = QVBoxLayout(quick_card)
        v_quick.setContentsMargins(20, 16, 20, 16)
        v_quick.setSpacing(12)

        lbl_quick = QLabel("QUICK ACTIONS")
        lbl_quick.setObjectName("SubSectionTitle")
        v_quick.addWidget(lbl_quick)

        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(12)

        btn_add_emp = QPushButton("+ Add Employee")
        btn_add_emp.setObjectName("PrimaryBtn")
        btn_add_emp.setFixedHeight(40)
        btn_add_emp.clicked.connect(self._on_add_employee_clicked)

        btn_attendance = QPushButton("📅 Mark Attendance")
        btn_attendance.setObjectName("SecondaryBtn")
        btn_attendance.setFixedHeight(40)
        btn_attendance.clicked.connect(lambda: self.navigate_to_page.emit(2))

        btn_salary = QPushButton("🧮 Calculate Salary")
        btn_salary.setObjectName("SecondaryBtn")
        btn_salary.setFixedHeight(40)
        btn_salary.clicked.connect(lambda: self.navigate_to_page.emit(3))

        btn_export = QPushButton("📊 Export Salary Sheet")
        btn_export.setObjectName("SecondaryBtn")
        btn_export.setFixedHeight(40)
        btn_export.clicked.connect(lambda: self.navigate_to_page.emit(4))

        actions_layout.addWidget(btn_add_emp)
        actions_layout.addWidget(btn_attendance)
        actions_layout.addWidget(btn_salary)
        actions_layout.addWidget(btn_export)
        v_quick.addLayout(actions_layout)
        self.content_layout.addWidget(quick_card)

        # ----------------------------------------------------
        # RECENT ACTIVITIES
        # - Recently added employees
        # - Recently updated attendance
        # - Latest payroll calculations
        # ----------------------------------------------------
        recent_card = QFrame()
        recent_card.setObjectName("CardWidget")
        v_recent = QVBoxLayout(recent_card)
        v_recent.setContentsMargins(20, 16, 20, 16)
        v_recent.setSpacing(12)

        lbl_recent = QLabel("RECENT ACTIVITIES")
        lbl_recent.setObjectName("SubSectionTitle")
        v_recent.addWidget(lbl_recent)

        self.table_recent = QTableWidget()
        self.table_recent.setColumnCount(4)
        self.table_recent.setHorizontalHeaderLabels(["Activity Type", "Details", "Date / Time", "Status"])
        self.table_recent.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table_recent.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.table_recent.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.table_recent.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.table_recent.setAlternatingRowColors(True)
        self.table_recent.verticalHeader().setVisible(False)
        self.table_recent.setSelectionBehavior(QTableWidget.SelectRows)
        self.table_recent.setMinimumHeight(240)
        v_recent.addWidget(self.table_recent)

        self.content_layout.addWidget(recent_card)
        self.content_layout.addStretch()

        scroll.setWidget(container)
        main_layout.addWidget(scroll)

    def _create_card(self, title: str, value: str, subtext: str):
        card = QFrame()
        card.setObjectName("KpiCard")
        v_layout = QVBoxLayout(card)
        v_layout.setContentsMargins(18, 16, 18, 16)
        v_layout.setSpacing(4)

        lbl_t = QLabel(title)
        lbl_t.setObjectName("KpiLabel")

        lbl_v = QLabel(value)
        lbl_v.setObjectName("KpiValue")

        lbl_s = QLabel(subtext)
        lbl_s.setObjectName("KpiSubtext")

        v_layout.addWidget(lbl_t)
        v_layout.addWidget(lbl_v)
        v_layout.addWidget(lbl_s)
        return card, lbl_v, lbl_s

    def _on_add_employee_clicked(self):
        self.navigate_to_page.emit(1)
        self.request_add_employee.emit()

    def refresh_data(self):
        today = date.today()

        # 1. Period info
        period_rows = DatabaseManager.execute_query(
            "SELECT * FROM payroll_periods ORDER BY id DESC LIMIT 1"
        )
        if period_rows:
            p = period_rows[0]
            self.lbl_period.setText(f"Current Payroll Period:  {p['start_date']}  to  {p['end_date']}  ({p['name']})")
        else:
            # Current calendar month as default display
            start_m = today.replace(day=1)
            self.lbl_period.setText(f"Current Payroll Period:  {start_m.isoformat()}  to  {today.isoformat()}")

        # 2. Total active employees
        emp_rows = DatabaseManager.execute_query(
            "SELECT COUNT(*) as cnt, COALESCE(SUM(basic_salary), 0) as total_basic FROM employees WHERE employment_status = 'Active'"
        )
        total_emp = emp_rows[0]["cnt"] if emp_rows else 0
        total_basic = Decimal(str(emp_rows[0]["total_basic"])) if emp_rows else Decimal("0.00")

        self.val_total_emp.setText(str(total_emp))
        self.sub_total_emp.setText(f"{total_emp} active employees")
        self.val_basic.setText(format_currency(total_basic))

        # 3. Today's attendance
        att_rows = DatabaseManager.execute_query(
            "SELECT COUNT(*) as present_cnt FROM attendance WHERE attendance_date = ? AND attendance_status IN ('Present', 'Late')",
            (today.isoformat(),)
        )
        present_cnt = att_rows[0]["present_cnt"] if att_rows else 0
        self.val_present.setText(f"{present_cnt} / {total_emp}")
        self.sub_present.setText("Active employees present")

        # 4. Estimated / Last Finalized Net Salary
        last_payroll = DatabaseManager.execute_query(
            "SELECT total_net FROM payroll_runs ORDER BY id DESC LIMIT 1"
        )
        if last_payroll and last_payroll[0]["total_net"] > 0:
            total_net = Decimal(str(last_payroll[0]["total_net"]))
            self.val_net.setText(format_currency(total_net))
            self.sub_net.setText("From latest payroll run")
        else:
            # Estimate: Basic minus approx 8% EPF
            est_net = total_basic * Decimal("0.92")
            self.val_net.setText(format_currency(est_net))
            self.sub_net.setText("Estimated from basic salaries")

        # 5. Recent Activities
        self._load_recent_activities(today)

    def _load_recent_activities(self, today: date):
        activities = []

        # Latest employees added
        recent_emps = DatabaseManager.execute_query(
            "SELECT employee_number, full_name, date_joined FROM employees ORDER BY id DESC LIMIT 3"
        )
        for emp in recent_emps:
            activities.append((
                "Employee Added",
                f"{emp['employee_number']} - {emp['full_name']}",
                emp['date_joined'] or "Recent",
                "Active"
            ))

        # Latest attendance entry date
        recent_att = DatabaseManager.execute_query(
            "SELECT attendance_date, COUNT(*) as cnt FROM attendance GROUP BY attendance_date ORDER BY attendance_date DESC LIMIT 2"
        )
        for att in recent_att:
            activities.append((
                "Attendance Updated",
                f"Recorded punches for {att['cnt']} staff members",
                att['attendance_date'],
                "Logged"
            ))

        # Latest payroll calculations
        recent_payrolls = DatabaseManager.execute_query(
            "SELECT p.name, r.status, r.run_date FROM payroll_runs r JOIN payroll_periods p ON r.period_id = p.id ORDER BY r.id DESC LIMIT 2"
        )
        for p in recent_payrolls:
            activities.append((
                "Payroll Run",
                f"Period: {p['name']}",
                p['run_date'] or "Current",
                p['status']
            ))

        self.table_recent.setRowCount(len(activities))
        for row_idx, act in enumerate(activities):
            item0 = QTableWidgetItem(act[0])
            item0.setTextAlignment(Qt.AlignCenter)
            item1 = QTableWidgetItem(act[1])
            item2 = QTableWidgetItem(act[2])
            item2.setTextAlignment(Qt.AlignCenter)
            item3 = QTableWidgetItem(act[3])
            item3.setTextAlignment(Qt.AlignCenter)

            if act[3] in ("Finalized", "Active", "Logged"):
                item3.setForeground(Qt.darkGreen)
            elif act[3] == "Draft":
                item3.setForeground(Qt.darkYellow)

            self.table_recent.setItem(row_idx, 0, item0)
            self.table_recent.setItem(row_idx, 1, item1)
            self.table_recent.setItem(row_idx, 2, item2)
            self.table_recent.setItem(row_idx, 3, item3)
