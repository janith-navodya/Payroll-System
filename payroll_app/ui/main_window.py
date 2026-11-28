"""
Main Application Window for Sri Lankan Payroll Management System.
Features:
- Exactly 6 main sections:
  1. Dashboard
  2. Employees
  3. Attendance
  4. Salary & Payroll
  5. Reports
  6. Settings
- Clean Dark Navy Blue sidebar (#172554) with Segoe UI typography
- Starts maximized on Windows 10 & 11
- F11 full-screen toggle support
- Responsive QStackedWidget layout
"""

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QListWidget,
    QListWidgetItem, QStackedWidget, QFrame, QPushButton, QMessageBox, QApplication
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QKeySequence, QShortcut

from ..core.config import APP_NAME, APP_VERSION, COMPANY_DEFAULT_NAME
from ..database.connection import DatabaseManager
from ..core.security import UserSession
from .theme import ThemeManager

from .views.dashboard_view import DashboardView
from .views.employees_view import EmployeesView
from .views.attendance_view import AttendanceView
from .views.salary_payroll_view import SalaryPayrollView
from .views.reports_view import ReportsView
from .views.settings_view import SettingsView


class MainWindow(QMainWindow):
    NAV_ITEMS = [
        "1.  Dashboard",
        "2.  Employees",
        "3.  Attendance",
        "4.  Salary & Payroll",
        "5.  Reports",
        "6.  Settings"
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
        # 1. SIDEBAR CONTAINER (Left - Deep Navy #172554)
        # ----------------------------------------------------
        sidebar_frame = QFrame()
        sidebar_frame.setObjectName("SidebarContainer")
        sidebar_frame.setFixedWidth(230)
        sidebar_layout = QVBoxLayout(sidebar_frame)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        # Logo / Branding Area
        logo_area = QFrame()
        logo_area.setObjectName("SidebarLogoArea")
        v_logo = QVBoxLayout(logo_area)
        v_logo.setContentsMargins(18, 20, 18, 20)
        v_logo.setSpacing(4)

        lbl_logo_title = QLabel("CEYLON PAYROLL")
        lbl_logo_title.setObjectName("SidebarTitle")
        lbl_logo_sub = QLabel("Institute Management")
        lbl_logo_sub.setObjectName("SidebarSubtitle")

        v_logo.addWidget(lbl_logo_title)
        v_logo.addWidget(lbl_logo_sub)
        sidebar_layout.addWidget(logo_area)

        # Navigation List (Exactly 6 items)
        self.nav_list = QListWidget()
        self.nav_list.setObjectName("SidebarList")
        for item_text in self.NAV_ITEMS:
            item = QListWidgetItem(item_text)
            self.nav_list.addItem(item)

        self.nav_list.currentRowChanged.connect(self.on_navigation_change)
        sidebar_layout.addWidget(self.nav_list, 1)

        # Bottom System Info
        info_frame = QFrame()
        info_frame.setStyleSheet("background-color: #0F172A; border-top: 1px solid #1E293B; padding: 12px 16px;")
        v_info = QVBoxLayout(info_frame)
        v_info.setContentsMargins(0, 0, 0, 0)
        v_info.setSpacing(2)
        lbl_mode = QLabel("Offline Standalone")
        lbl_mode.setStyleSheet("color: #4ADE80; font-size: 11px; font-weight: 600;")
        lbl_ver = QLabel(f"Version {APP_VERSION}")
        lbl_ver.setStyleSheet("color: #64748B; font-size: 10.5px;")
        v_info.addWidget(lbl_mode)
        v_info.addWidget(lbl_ver)
        sidebar_layout.addWidget(info_frame)

        main_layout.addWidget(sidebar_frame)

        # ----------------------------------------------------
        # 2. MAIN CONTENT AREA (Right)
        # ----------------------------------------------------
        content_frame = QFrame()
        content_layout = QVBoxLayout(content_frame)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # Top Header Bar
        top_bar = QFrame()
        top_bar.setObjectName("TopHeaderBar")
        top_bar.setFixedHeight(50)
        h_top = QHBoxLayout(top_bar)
        h_top.setContentsMargins(20, 0, 20, 0)

        self.lbl_page_title = QLabel("Dashboard")
        self.lbl_page_title.setObjectName("HeaderTitle")
        h_top.addWidget(self.lbl_page_title)
        h_top.addStretch()

        # Company badge
        comp_rows = DatabaseManager.execute_query("SELECT name FROM companies LIMIT 1")
        comp_name = comp_rows[0]["name"] if comp_rows else COMPANY_DEFAULT_NAME
        lbl_company = QLabel(comp_name)
        lbl_company.setStyleSheet("font-size: 12.5px; font-weight: 600; color: #1E293B; margin-right: 16px;")
        h_top.addWidget(lbl_company)

        # User Profile Badge
        user = UserSession.get_current_user()
        username = user["username"] if user else "Administrator"
        lbl_user = QLabel(f"User: {username}")
        lbl_user.setStyleSheet("font-size: 12px; font-weight: 600; color: #2563EB; background: #EFF6FF; padding: 5px 12px; border-radius: 6px;")
        h_top.addWidget(lbl_user)

        # Theme toggle button
        cur_theme = ThemeManager.get_current_theme()
        theme_btn_text = "Dark Theme" if cur_theme == "light" else "Light Theme"
        self.btn_theme = QPushButton(theme_btn_text)
        self.btn_theme.setObjectName("SecondaryBtn")
        self.btn_theme.setFixedHeight(30)
        self.btn_theme.clicked.connect(self.toggle_theme)
        h_top.addWidget(self.btn_theme)

        btn_fs = QPushButton("Fullscreen (F11)")
        btn_fs.setObjectName("SecondaryBtn")
        btn_fs.setFixedHeight(30)
        btn_fs.clicked.connect(self.toggle_fullscreen)
        h_top.addWidget(btn_fs)

        content_layout.addWidget(top_bar)

        # ----------------------------------------------------
        # 3. STACKED WIDGET (6 Views)
        # ----------------------------------------------------
        self.stack = QStackedWidget()

        self.view_dashboard = DashboardView()
        self.view_employees = EmployeesView()
        self.view_attendance = AttendanceView()
        self.view_salary_payroll = SalaryPayrollView()
        self.view_reports = ReportsView()
        self.view_settings = SettingsView()

        # Connect Dashboard signals
        self.view_dashboard.navigate_to_page.connect(self.navigate_to_index)
        self.view_dashboard.request_add_employee.connect(self.view_employees.open_add_dialog)

        self.stack.addWidget(self.view_dashboard)        # 0
        self.stack.addWidget(self.view_employees)        # 1
        self.stack.addWidget(self.view_attendance)       # 2
        self.stack.addWidget(self.view_salary_payroll)   # 3
        self.stack.addWidget(self.view_reports)          # 4
        self.stack.addWidget(self.view_settings)         # 5

        content_layout.addWidget(self.stack, 1)
        main_layout.addWidget(content_frame, 1)

        # Default to Dashboard
        self.nav_list.setCurrentRow(0)

    def on_navigation_change(self, index: int):
        if 0 <= index < self.stack.count():
            self.stack.setCurrentIndex(index)
            clean_title = self.NAV_ITEMS[index].split(".")[1].strip()
            self.lbl_page_title.setText(clean_title)

            # Auto-refresh views when selected
            if index == 0:
                self.view_dashboard.refresh_data()
            elif index == 1:
                self.view_employees.refresh_employees()
            elif index == 2:
                self.view_attendance.load_attendance_for_date()
            elif index == 3:
                self.view_salary_payroll.load_periods()
            elif index == 4:
                self.view_reports.load_periods_and_employees()
            elif index == 5:
                self.view_settings.load_settings()

    def navigate_to_index(self, index: int):
        if 0 <= index < len(self.NAV_ITEMS):
            self.nav_list.setCurrentRow(index)

    def toggle_fullscreen(self):
        if self.isFullScreen():
            self.showMaximized()
        else:
            self.showFullScreen()

    def toggle_theme(self):
        app = QApplication.instance()
        new_theme = ThemeManager.toggle_theme(app)
        self.btn_theme.setText("Light Theme" if new_theme == "dark" else "Dark Theme")
