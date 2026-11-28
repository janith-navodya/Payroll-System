"""
Main Application Window for Sri Lankan Payroll & HR Management System.
Features:
- Starts in maximized window mode
- Supports full-screen mode toggle (F11 or header button)
- Modern 20-item sidebar navigation with active indicator
- Top header with company name, active user badge, and quick shortcuts
- QStackedWidget hosting all 20 enterprise modules
- Single instance lock and offline durability
"""

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QListWidget,
    QListWidgetItem, QStackedWidget, QFrame, QPushButton, QMessageBox
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QKeySequence, QShortcut

from ..core.config import APP_NAME, APP_VERSION, COMPANY_DEFAULT_NAME
from ..database.connection import DatabaseManager
from ..core.security import UserSession

from .views.dashboard_view import DashboardView
from .views.employee_view import EmployeeView
from .views.attendance_view import AttendanceView
from .views.shift_roster_view import ShiftRosterView
from .views.leave_view import LeaveView
from .views.payroll_periods_view import PayrollPeriodsView
from .views.salary_structures_view import SalaryStructuresView
from .views.deductions_view import DeductionsView
from .views.loans_advances_view import LoansAdvancesView
from .views.bonuses_allowances_view import BonusesAllowancesView
from .views.epf_etf_view import EpfEtfView
from .views.apit_tax_view import ApitTaxView
from .views.payroll_processing_view import PayrollProcessingView
from .views.payslips_view import PayslipsView
from .views.bank_payments_view import BankPaymentsView
from .views.reports_view import ReportsView
from .views.gratuity_settlement_view import GratuitySettlementView
from .views.employee_history_view import EmployeeHistoryView
from .views.settings_view import SettingsView
from .views.backup_recovery_view import BackupRecoveryView


class MainWindow(QMainWindow):
    NAV_ITEMS = [
        "1.  Dashboard",
        "2.  Employee Management",
        "3.  Attendance Management",
        "4.  Shift & Roster",
        "5.  Leave Management",
        "6.  Payroll Periods",
        "7.  Salary Structures",
        "8.  Deductions Management",
        "9.  Loans & Advances",
        "10. Bonuses & Allowances",
        "11. EPF & ETF Statutory",
        "12. APIT Tax Management",
        "13. Payroll Processing",
        "14. Individual Payslips",
        "15. Bank Payments",
        "16. Reports & Analytics",
        "17. Gratuity & Settlements",
        "18. Employee History",
        "19. Company Settings",
        "20. Backup & Recovery"
    ]

    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} - v{APP_VERSION} [OFFLINE]")
        self.resize(1366, 768)

        # Full-Screen Shortcut (F11)
        self.shortcut_f11 = QShortcut(QKeySequence("F11"), self)
        self.shortcut_f11.activated.connect(self.toggle_fullscreen)

        self.init_ui()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ----------------------------------------------------
        # 1. SIDEBAR CONTAINER (Left)
        # ----------------------------------------------------
        sidebar_frame = QFrame()
        sidebar_frame.setObjectName("SidebarContainer")
        sidebar_frame.setFixedWidth(240)
        sidebar_layout = QVBoxLayout(sidebar_frame)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        # Logo / Branding Area
        logo_area = QFrame()
        logo_area.setObjectName("SidebarLogoArea")
        v_logo = QVBoxLayout(logo_area)
        v_logo.setContentsMargins(14, 16, 14, 16)
        v_logo.setSpacing(3)

        lbl_logo_title = QLabel("CEYLON PAYROLL")
        lbl_logo_title.setObjectName("SidebarTitle")
        lbl_logo_sub = QLabel("HR & Statutory Management")
        lbl_logo_sub.setObjectName("SidebarSubtitle")

        v_logo.addWidget(lbl_logo_title)
        v_logo.addWidget(lbl_logo_sub)
        sidebar_layout.addWidget(logo_area)

        # Navigation List (20 Items)
        self.nav_list = QListWidget()
        self.nav_list.setObjectName("SidebarList")
        for item_text in self.NAV_ITEMS:
            item = QListWidgetItem(item_text)
            self.nav_list.addItem(item)

        self.nav_list.currentRowChanged.connect(self.on_navigation_change)
        sidebar_layout.addWidget(self.nav_list)

        # Bottom System Info Badge
        lbl_offline = QLabel("● Operating Fully Offline\nSQLite WAL Transaction Engine")
        lbl_offline.setStyleSheet("color: #64748B; font-size: 11px; padding: 12px 14px; background: #080D1A;")
        sidebar_layout.addWidget(lbl_offline)

        main_layout.addWidget(sidebar_frame)

        # ----------------------------------------------------
        # 2. MAIN CONTENT AREA (Right)
        # ----------------------------------------------------
        right_container = QWidget()
        right_layout = QVBoxLayout(right_container)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        # Top Header Bar
        top_bar = QFrame()
        top_bar.setObjectName("TopHeaderBar")
        top_bar.setFixedHeight(54)
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(20, 0, 20, 0)

        # Active Company Label
        companies = DatabaseManager.execute_query("SELECT name FROM companies LIMIT 1")
        comp_name = companies[0]["name"] if companies else COMPANY_DEFAULT_NAME
        self.lbl_header_company = QLabel(comp_name)
        self.lbl_header_company.setObjectName("HeaderTitle")
        top_layout.addWidget(self.lbl_header_company)
        top_layout.addStretch()

        # User Badge & Fullscreen Toggle
        user = UserSession.get_user()
        user_display = f"👤 {user.get('full_name', 'Administrator')} ({user.get('role', 'Admin')})" if user else "👤 Administrator"
        lbl_user = QLabel(user_display)
        lbl_user.setStyleSheet("font-weight: 600; color: #1B365D; margin-right: 14px;")
        top_layout.addWidget(lbl_user)

        self.btn_fs = QPushButton("⛶ Full Screen (F11)")
        self.btn_fs.setObjectName("SecondaryBtn")
        self.btn_fs.clicked.connect(self.toggle_fullscreen)
        top_layout.addWidget(self.btn_fs)

        right_layout.addWidget(top_bar)

        # Stacked Pages Widget
        self.stack = QStackedWidget()

        # Instantiate all 20 views
        self.view_dashboard = DashboardView()
        self.view_employees = EmployeeView()
        self.view_attendance = AttendanceView()
        self.view_shifts = ShiftRosterView()
        self.view_leave = LeaveView()
        self.view_periods = PayrollPeriodsView()
        self.view_structures = SalaryStructuresView()
        self.view_deductions = DeductionsView()
        self.view_loans = LoansAdvancesView()
        self.view_bonuses = BonusesAllowancesView()
        self.view_epf = EpfEtfView()
        self.view_apit = ApitTaxView()
        self.view_payroll = PayrollProcessingView()
        self.view_payslips = PayslipsView()
        self.view_payments = BankPaymentsView()
        self.view_reports = ReportsView()
        self.view_gratuity = GratuitySettlementView()
        self.view_history = EmployeeHistoryView()
        self.view_settings = SettingsView()
        self.view_backup = BackupRecoveryView()

        # Add to stack in index order (0 to 19)
        self.stack.addWidget(self.view_dashboard)       # 0
        self.stack.addWidget(self.view_employees)       # 1
        self.stack.addWidget(self.view_attendance)      # 2
        self.stack.addWidget(self.view_shifts)          # 3
        self.stack.addWidget(self.view_leave)           # 4
        self.stack.addWidget(self.view_periods)         # 5
        self.stack.addWidget(self.view_structures)      # 6
        self.stack.addWidget(self.view_deductions)      # 7
        self.stack.addWidget(self.view_loans)           # 8
        self.stack.addWidget(self.view_bonuses)         # 9
        self.stack.addWidget(self.view_epf)             # 10
        self.stack.addWidget(self.view_apit)            # 11
        self.stack.addWidget(self.view_payroll)         # 12
        self.stack.addWidget(self.view_payslips)        # 13
        self.stack.addWidget(self.view_payments)        # 14
        self.stack.addWidget(self.view_reports)         # 15
        self.stack.addWidget(self.view_gratuity)        # 16
        self.stack.addWidget(self.view_history)         # 17
        self.stack.addWidget(self.view_settings)        # 18
        self.stack.addWidget(self.view_backup)          # 19

        right_layout.addWidget(self.stack)
        main_layout.addWidget(right_container)

        # Select Dashboard initially
        self.nav_list.setCurrentRow(0)

    def on_navigation_change(self, row: int):
        if 0 <= row < self.stack.count():
            self.stack.setCurrentIndex(row)
            # Auto refresh views on tab change
            current_widget = self.stack.widget(row)
            if hasattr(current_widget, "refresh_data"):
                current_widget.refresh_data()
            elif hasattr(current_widget, "load_data"):
                current_widget.load_data()
            elif hasattr(current_widget, "load_employees"):
                current_widget.load_employees()

    def toggle_fullscreen(self):
        if self.isFullScreen():
            self.showMaximized()
            self.btn_fs.setText("⛶ Full Screen (F11)")
        else:
            self.showFullScreen()
            self.btn_fs.setText("🗗 Exit Full Screen (F11)")
