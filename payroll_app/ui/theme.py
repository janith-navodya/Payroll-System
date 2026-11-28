"""
Dual Light & Dark Theme and QSS Engine for Sri Lankan Payroll Management System.
Supports instant runtime switching between clean Financial Light Mode and Modern Slate Dark Mode.
Includes comprehensive styling for QCalendarWidget, QDoubleSpinBox, QSpinBox, QComboBox,
tables, dialogs, buttons, and navigation.
"""

from typing import Optional
from PySide6.QtWidgets import QApplication

# ----------------------------------------------------
# 1. LIGHT THEME PALETTE
# ----------------------------------------------------
LIGHT_PALETTE = {
    "bg_main": "#F5F7FB",
    "bg_card": "#FFFFFF",
    "bg_header": "#FFFFFF",
    "bg_sidebar": "#172554",
    "bg_sidebar_logo": "#0F172A",
    "bg_sidebar_hover": "#1E3A8A",
    "bg_sidebar_active": "#2563EB",
    "text_main": "#1E293B",
    "text_muted": "#64748B",
    "text_light": "#FFFFFF",
    "border": "#CBD5E1",
    "border_light": "#E2E8F0",
    "primary": "#2563EB",
    "primary_hover": "#1D4ED8",
    "primary_light": "#EFF6FF",
    "success": "#16A34A",
    "success_hover": "#15803D",
    "warning": "#D97706",
    "danger": "#DC2626",
    "danger_hover": "#B91C1C",
    "input_bg": "#FFFFFF",
    "table_alt": "#F8FAFC",
    "table_header": "#F1F5F9",
    "calendar_header": "#F8FAFC",
    "calendar_cell": "#FFFFFF",
    "calendar_text": "#1E293B",
}

# ----------------------------------------------------
# 2. DARK THEME PALETTE
# ----------------------------------------------------
DARK_PALETTE = {
    "bg_main": "#0F172A",
    "bg_card": "#1E293B",
    "bg_header": "#1E293B",
    "bg_sidebar": "#0B132B",
    "bg_sidebar_logo": "#050914",
    "bg_sidebar_hover": "#1C2D4A",
    "bg_sidebar_active": "#3B82F6",
    "text_main": "#F8FAFC",
    "text_muted": "#94A3B8",
    "text_light": "#FFFFFF",
    "border": "#334155",
    "border_light": "#1E293B",
    "primary": "#3B82F6",
    "primary_hover": "#2563EB",
    "primary_light": "#1E3A8A",
    "success": "#22C55E",
    "success_hover": "#16A34A",
    "warning": "#F59E0B",
    "danger": "#EF4444",
    "danger_hover": "#DC2626",
    "input_bg": "#0F172A",
    "table_alt": "#192438",
    "table_header": "#0D1527",
    "calendar_header": "#1E293B",
    "calendar_cell": "#0F172A",
    "calendar_text": "#F8FAFC",
}


def build_qss(colors: dict, is_dark: bool = False) -> str:
    """Generate complete, bug-free QSS stylesheet with zero clipping and high contrast."""
    return f"""
/* ====================================================
   BASE APPLICATION TYPOGRAPHY & WINDOW
   ==================================================== */
QWidget {{
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 13px;
    color: {colors["text_main"]};
}}

QMainWindow, QDialog {{
    background-color: {colors["bg_main"]};
}}

/* ScrollBars */
QScrollBar:vertical {{
    border: none;
    background: {colors["bg_main"]};
    width: 10px;
    margin: 0;
    border-radius: 5px;
}}
QScrollBar::handle:vertical {{
    background: {colors["border"]};
    min-height: 30px;
    border-radius: 5px;
}}
QScrollBar::handle:vertical:hover {{
    background: {colors["primary"]};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}
QScrollBar:horizontal {{
    border: none;
    background: {colors["bg_main"]};
    height: 10px;
    margin: 0;
    border-radius: 5px;
}}
QScrollBar::handle:horizontal {{
    background: {colors["border"]};
    min-width: 30px;
    border-radius: 5px;
}}
QScrollBar::handle:horizontal:hover {{
    background: {colors["primary"]};
}}

/* ====================================================
   SIDEBAR & HEADER
   ==================================================== */
#SidebarContainer {{
    background-color: {colors["bg_sidebar"]};
    border-right: 1px solid {colors["border"]};
}}

#SidebarLogoArea {{
    padding: 18px 16px;
    background-color: {colors["bg_sidebar_logo"]};
    border-bottom: 1px solid {colors["border"]};
}}

#SidebarTitle {{
    color: #FFFFFF;
    font-size: 16px;
    font-weight: 700;
}}

#SidebarSubtitle {{
    color: #93C5FD;
    font-size: 11px;
}}

#SidebarList {{
    background-color: transparent;
    border: none;
    outline: none;
    padding: 10px 8px;
}}

#SidebarList::item {{
    color: #CBD5E1;
    font-size: 13.5px;
    font-weight: 500;
    padding: 12px 14px;
    border-radius: 6px;
    margin-bottom: 4px;
}}

#SidebarList::item:hover {{
    background-color: {colors["bg_sidebar_hover"]};
    color: #FFFFFF;
}}

#SidebarList::item:selected {{
    background-color: {colors["bg_sidebar_active"]};
    color: #FFFFFF;
    font-weight: 700;
}}

#TopHeaderBar {{
    background-color: {colors["bg_header"]};
    border-bottom: 1px solid {colors["border"]};
}}

#HeaderTitle {{
    font-size: 16px;
    font-weight: 700;
    color: {colors["text_main"]};
}}

/* ====================================================
   TYPOGRAPHY HEADINGS
   ==================================================== */
#MainPageTitle {{
    font-size: 20px;
    font-weight: 700;
    color: {colors["text_main"]};
}}

#SectionTitle {{
    font-size: 16px;
    font-weight: 700;
    color: {colors["text_main"]};
}}

#SubSectionTitle {{
    font-size: 14px;
    font-weight: 600;
    color: {colors["text_muted"]};
}}

/* ====================================================
   CARDS & CONTAINERS
   ==================================================== */
.CardWidget, #CardWidget {{
    background-color: {colors["bg_card"]};
    border: 1px solid {colors["border"]};
    border-radius: 8px;
    padding: 16px;
}}

#KpiCard {{
    background-color: {colors["bg_card"]};
    border: 1px solid {colors["border"]};
    border-radius: 8px;
    padding: 14px 18px;
}}
#KpiCard:hover {{
    border-color: {colors["primary"]};
}}
#KpiLabel {{
    font-size: 11.5px;
    font-weight: 600;
    color: {colors["text_muted"]};
    text-transform: uppercase;
}}
#KpiValue {{
    font-size: 22px;
    font-weight: 700;
    color: {colors["text_main"]};
    margin-top: 4px;
}}
#KpiSubtext {{
    font-size: 11px;
    color: {colors["text_muted"]};
}}

/* ====================================================
   BUTTONS
   ==================================================== */
QPushButton {{
    background-color: {colors["primary"]};
    color: #FFFFFF;
    border: 1px solid transparent;
    padding: 6px 14px;
    border-radius: 6px;
    font-weight: 600;
    font-size: 12.5px;
    min-height: 24px;
}}
QPushButton:hover {{
    background-color: {colors["primary_hover"]};
}}
QPushButton:disabled {{
    background-color: {colors["border"]};
    color: {colors["text_muted"]};
    border-color: {colors["border"]};
}}

QPushButton#PrimaryBtn {{
    background-color: {colors["primary"]};
    color: #FFFFFF;
    border: none;
}}
QPushButton#PrimaryBtn:hover {{
    background-color: {colors["primary_hover"]};
}}

QPushButton#SecondaryBtn {{
    background-color: {colors["bg_card"]};
    color: {colors["text_main"]};
    border: 1px solid {colors["border"]};
}}
QPushButton#SecondaryBtn:hover {{
    background-color: {colors["border_light"]};
    border-color: {colors["primary"]};
}}

QPushButton#SuccessBtn {{
    background-color: {colors["success"]};
    color: #FFFFFF;
    border: none;
}}
QPushButton#SuccessBtn:hover {{
    background-color: {colors["success_hover"]};
}}

QPushButton#DangerBtn {{
    background-color: {colors["danger"]};
    color: #FFFFFF;
    border: none;
}}
QPushButton#DangerBtn:hover {{
    background-color: {colors["danger_hover"]};
}}

/* Action buttons in tables */
QPushButton.TableActionBtn {{
    padding: 3px 8px;
    font-size: 11.5px;
    min-height: 22px;
    border-radius: 4px;
}}

/* ====================================================
   INPUT CONTROLS
   ==================================================== */
QLineEdit, QTextEdit {{
    background-color: {colors["input_bg"]};
    border: 1px solid {colors["border"]};
    border-radius: 6px;
    padding: 5px 8px;
    color: {colors["text_main"]};
    font-size: 13px;
    min-height: 24px;
    selection-background-color: {colors["primary"]};
    selection-color: #FFFFFF;
}}
QLineEdit:focus, QTextEdit:focus {{
    border: 1px solid {colors["primary"]};
}}

/* SpinBoxes with clean native steppers (eliminates combobox arrow leak) */
QSpinBox, QDoubleSpinBox {{
    background-color: {colors["input_bg"]};
    border: 1px solid {colors["border"]};
    border-radius: 6px;
    padding: 4px 24px 4px 8px;
    color: {colors["text_main"]};
    font-size: 13px;
    min-height: 24px;
}}
QSpinBox:focus, QDoubleSpinBox:focus {{
    border: 1px solid {colors["primary"]};
}}
QSpinBox::up-button, QDoubleSpinBox::up-button {{
    subcontrol-origin: border;
    subcontrol-position: top right;
    width: 20px;
    height: 14px;
    border-left: 1px solid {colors["border"]};
    border-bottom: 1px solid {colors["border"]};
    background-color: {colors["border_light"]};
}}
QSpinBox::down-button, QDoubleSpinBox::down-button {{
    subcontrol-origin: border;
    subcontrol-position: bottom right;
    width: 20px;
    height: 14px;
    border-left: 1px solid {colors["border"]};
    background-color: {colors["border_light"]};
}}
QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {{
    width: 0;
    height: 0;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-bottom: 4px solid {colors["text_muted"]};
}}
QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {{
    width: 0;
    height: 0;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 4px solid {colors["text_muted"]};
}}

/* DateEdit */
QDateEdit {{
    background-color: {colors["input_bg"]};
    border: 1px solid {colors["border"]};
    border-radius: 6px;
    padding: 4px 26px 4px 8px;
    color: {colors["text_main"]};
    font-size: 13px;
    min-height: 24px;
}}
QDateEdit:focus {{
    border: 1px solid {colors["primary"]};
}}
QDateEdit::drop-down {{
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 22px;
    border-left: 1px solid {colors["border"]};
    background-color: {colors["border_light"]};
}}
QDateEdit::down-arrow {{
    width: 0;
    height: 0;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid {colors["text_muted"]};
}}

/* ====================================================
   QCALENDARWIDGET (Clean, high-contrast, no dark patches)
   ==================================================== */
QCalendarWidget {{
    background-color: {colors["bg_card"]};
    border: 1px solid {colors["border"]};
    border-radius: 6px;
}}
QCalendarWidget QWidget#qt_calendar_navigationbar {{
    background-color: {colors["calendar_header"]};
    border-bottom: 1px solid {colors["border"]};
    min-height: 36px;
}}
QCalendarWidget QToolButton {{
    color: {colors["text_main"]};
    background-color: transparent;
    font-weight: 600;
    font-size: 12.5px;
    border: none;
    border-radius: 4px;
    padding: 4px 8px;
    margin: 2px;
}}
QCalendarWidget QToolButton:hover {{
    background-color: {colors["border_light"]};
}}
QCalendarWidget QToolButton#qt_calendar_prevmonth, QCalendarWidget QToolButton#qt_calendar_nextmonth {{
    color: {colors["text_main"]};
    font-weight: 700;
    width: 26px;
}}
QCalendarWidget QSpinBox {{
    background-color: {colors["input_bg"]};
    color: {colors["text_main"]};
    border: 1px solid {colors["border"]};
    border-radius: 4px;
    padding: 2px 4px;
}}
QCalendarWidget QMenu {{
    background-color: {colors["bg_card"]};
    color: {colors["text_main"]};
    border: 1px solid {colors["border"]};
}}
QCalendarWidget QMenu::item:selected {{
    background-color: {colors["primary"]};
    color: #FFFFFF;
}}
QCalendarWidget QTableView {{
    background-color: {colors["bg_card"]};
    alternate-background-color: {colors["table_alt"]};
    selection-background-color: {colors["primary"]};
    selection-color: #FFFFFF;
    color: {colors["text_main"]};
    font-size: 12.5px;
    border: none;
}}
QCalendarWidget QHeaderView::section {{
    background-color: {colors["calendar_header"]};
    color: {colors["text_muted"]};
    font-weight: 600;
    font-size: 11px;
    padding: 4px;
    border: none;
    border-bottom: 1px solid {colors["border"]};
}}

/* ====================================================
   COMBOBOX
   ==================================================== */
QComboBox {{
    background-color: {colors["input_bg"]};
    border: 1px solid {colors["border"]};
    border-radius: 6px;
    padding: 4px 28px 4px 10px;
    color: {colors["text_main"]};
    font-size: 13px;
    min-height: 24px;
}}
QComboBox:focus {{
    border: 1px solid {colors["primary"]};
}}
QComboBox::drop-down {{
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 24px;
    border-left: 1px solid {colors["border"]};
    border-top-right-radius: 6px;
    border-bottom-right-radius: 6px;
    background-color: {colors["border_light"]};
}}
QComboBox::down-arrow {{
    width: 0;
    height: 0;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid {colors["text_muted"]};
}}
QComboBox QAbstractItemView {{
    background-color: {colors["bg_card"]};
    border: 1px solid {colors["border"]};
    color: {colors["text_main"]};
    selection-background-color: {colors["primary_light"]};
    selection-color: {colors["primary"] if not is_dark else "#FFFFFF"};
    outline: none;
    padding: 4px;
}}

/* ====================================================
   TABLES & LISTS
   ==================================================== */
QTableWidget {{
    background-color: {colors["bg_card"]};
    border: 1px solid {colors["border"]};
    border-radius: 6px;
    gridline-color: {colors["border_light"]};
    selection-background-color: {colors["primary_light"]};
    selection-color: {colors["text_main"]};
    font-size: 12.5px;
}}

QHeaderView::section {{
    background-color: {colors["table_header"]};
    color: {colors["text_main"]};
    padding: 8px 10px;
    font-weight: 600;
    font-size: 12px;
    border: none;
    border-bottom: 1px solid {colors["border"]};
    border-right: 1px solid {colors["border_light"]};
}}

QTableWidget::item {{
    padding: 6px 8px;
    border-bottom: 1px solid {colors["border_light"]};
}}
QTableWidget::item:selected {{
    background-color: {colors["primary_light"]};
    color: {colors["text_main"]};
}}

QListWidget {{
    background-color: {colors["bg_card"]};
    border: 1px solid {colors["border"]};
    border-radius: 6px;
}}

/* ====================================================
   TABS
   ==================================================== */
QTabWidget::pane {{
    border: 1px solid {colors["border"]};
    background-color: {colors["bg_card"]};
    border-radius: 6px;
    top: -1px;
}}

QTabBar::tab {{
    background-color: {colors["border_light"]};
    color: {colors["text_muted"]};
    padding: 8px 16px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    margin-right: 3px;
    font-weight: 600;
    font-size: 12.5px;
}}

QTabBar::tab:selected {{
    background-color: {colors["bg_card"]};
    color: {colors["primary"]};
    border: 1px solid {colors["border"]};
    border-bottom: 2px solid {colors["primary"]};
}}

QTabBar::tab:hover:!selected {{
    background-color: {colors["border"]};
    color: {colors["text_main"]};
}}

/* ====================================================
   RADIO & CHECKBOX
   ==================================================== */
QRadioButton, QCheckBox {{
    spacing: 8px;
    font-size: 13px;
    color: {colors["text_main"]};
    font-weight: 500;
}}
QRadioButton::indicator, QCheckBox::indicator {{
    width: 16px;
    height: 16px;
    border: 1px solid {colors["border"]};
    border-radius: 4px;
    background: {colors["input_bg"]};
}}
QRadioButton::indicator {{
    border-radius: 8px;
}}
QRadioButton::indicator:checked {{
    border: 4px solid {colors["primary"]};
    background: {colors["bg_card"]};
}}
QCheckBox::indicator:checked {{
    background-color: {colors["primary"]};
    border-color: {colors["primary"]};
}}
"""


class ThemeManager:
    """Manages application-wide Light / Dark theme state and persistence."""

    _CURRENT_THEME = "light"

    @classmethod
    def get_current_theme(cls) -> str:
        try:
            from ..database.connection import DatabaseManager
            rows = DatabaseManager.execute_query("SELECT value FROM app_settings WHERE key = 'ui_theme'")
            if rows and rows[0]["value"] in ("light", "dark"):
                cls._CURRENT_THEME = rows[0]["value"]
        except Exception:
            pass
        return cls._CURRENT_THEME

    @classmethod
    def get_stylesheet(cls, mode: Optional[str] = None) -> str:
        if not mode:
            mode = cls.get_current_theme()
        if mode == "dark":
            return build_qss(DARK_PALETTE, is_dark=True)
        return build_qss(LIGHT_PALETTE, is_dark=False)

    @classmethod
    def set_theme(cls, mode: str, app: Optional[QApplication] = None) -> str:
        cls._CURRENT_THEME = "dark" if mode == "dark" else "light"
        try:
            from ..database.connection import DatabaseManager
            DatabaseManager.execute_update(
                """INSERT INTO app_settings (key, value, description)
                   VALUES ('ui_theme', ?, 'Active UI Theme')
                   ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = CURRENT_TIMESTAMP""",
                (cls._CURRENT_THEME,)
            )
        except Exception:
            pass

        if app:
            app.setStyleSheet(cls.get_stylesheet(cls._CURRENT_THEME))
        return cls._CURRENT_THEME

    @classmethod
    def toggle_theme(cls, app: Optional[QApplication] = None) -> str:
        current = cls.get_current_theme()
        new_mode = "dark" if current == "light" else "light"
        return cls.set_theme(new_mode, app)


# Backward-compatible global stylesheet string
APP_STYLESHEET = build_qss(LIGHT_PALETTE, is_dark=False)
