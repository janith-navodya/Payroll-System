"""
Clean Professional Theme and QSS Stylesheet for Sri Lankan Payroll Management System.
Designed specifically for office staff managing 20-25 employees.
Eliminates text clipping, emoji glitches, squashed fonts, and invisible combo boxes.

Palette:
- Primary: #2563EB (Royal Blue)
- Sidebar: #172554 (Deep Navy Blue)
- Main Background: #F5F7FB (Soft Light Grey)
- Card Background: #FFFFFF (Crisp White)
- Primary Text: #1E293B (Dark Slate)
- Secondary Text: #64748B (Muted Slate)
- Success: #16A34A (Green)
- Warning: #D97706 (Amber)
- Danger: #DC2626 (Red)
- Border: #CBD5E1 (Light Grey Border)
"""

# Color Palette Constants
COLOR_PRIMARY = "#2563EB"
COLOR_PRIMARY_HOVER = "#1D4ED8"
COLOR_PRIMARY_LIGHT = "#EFF6FF"
COLOR_SIDEBAR = "#172554"
COLOR_SIDEBAR_HOVER = "#1E3A8A"
COLOR_SIDEBAR_ACTIVE = "#2563EB"
COLOR_BG_MAIN = "#F5F7FB"
COLOR_BG_CARD = "#FFFFFF"
COLOR_TEXT_MAIN = "#1E293B"
COLOR_TEXT_MUTED = "#64748B"
COLOR_BORDER = "#CBD5E1"
COLOR_SUCCESS = "#16A34A"
COLOR_SUCCESS_HOVER = "#15803D"
COLOR_WARNING = "#D97706"
COLOR_DANGER = "#DC2626"
COLOR_DANGER_HOVER = "#B91C1C"

APP_STYLESHEET = """
/* Base typography and background */
QWidget {
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 13px;
    color: #1E293B;
}

QMainWindow, QDialog {
    background-color: #F5F7FB;
}

/* ScrollBars */
QScrollBar:vertical {
    border: none;
    background: #F1F5F9;
    width: 10px;
    margin: 0;
    border-radius: 5px;
}
QScrollBar::handle:vertical {
    background: #CBD5E1;
    min-height: 30px;
    border-radius: 5px;
}
QScrollBar::handle:vertical:hover {
    background: #94A3B8;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}
QScrollBar:horizontal {
    border: none;
    background: #F1F5F9;
    height: 10px;
    margin: 0;
    border-radius: 5px;
}
QScrollBar::handle:horizontal {
    background: #CBD5E1;
    min-width: 30px;
    border-radius: 5px;
}

/* Sidebar Navigation */
#SidebarContainer {
    background-color: #172554;
    border-right: 1px solid #1E3A8A;
}

#SidebarLogoArea {
    padding: 20px 16px;
    background-color: #0F172A;
    border-bottom: 1px solid #1E293B;
}

#SidebarTitle {
    color: #FFFFFF;
    font-size: 16px;
    font-weight: 700;
}

#SidebarSubtitle {
    color: #93C5FD;
    font-size: 11.5px;
    font-weight: 500;
}

QListWidget#SidebarList {
    background-color: transparent;
    border: none;
    outline: none;
    padding: 10px 8px;
}

QListWidget#SidebarList::item {
    color: #CBD5E1;
    padding: 12px 14px;
    border-radius: 6px;
    margin-bottom: 4px;
    font-weight: 500;
    font-size: 13.5px;
}

QListWidget#SidebarList::item:hover {
    background-color: #1E3A8A;
    color: #FFFFFF;
}

QListWidget#SidebarList::item:selected {
    background-color: #2563EB;
    color: #FFFFFF;
    font-weight: 600;
}

/* Top Header Bar */
#TopHeaderBar {
    background-color: #FFFFFF;
    border-bottom: 1px solid #E2E8F0;
    padding: 8px 24px;
}

#HeaderTitle {
    font-size: 18px;
    font-weight: 700;
    color: #1E293B;
}

#HeaderSubtitle {
    font-size: 12px;
    color: #64748B;
}

/* Typography Headings */
#MainPageTitle {
    font-size: 22px;
    font-weight: 700;
    color: #1E293B;
}

#SectionTitle {
    font-size: 17px;
    font-weight: 700;
    color: #1E293B;
}

#SubSectionTitle {
    font-size: 14px;
    font-weight: 600;
    color: #334155;
}

/* Cards & Containers */
.CardWidget, #CardWidget {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 16px;
}

/* KPI Summary Cards */
#KpiCard {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 14px 18px;
}
#KpiCard:hover {
    border-color: #93C5FD;
}
#KpiLabel {
    font-size: 11.5px;
    font-weight: 600;
    color: #64748B;
    text-transform: uppercase;
}
#KpiValue {
    font-size: 22px;
    font-weight: 700;
    color: #1E293B;
    margin-top: 4px;
}
#KpiSubtext {
    font-size: 11px;
    color: #94A3B8;
}

/* Global Buttons - Generous sizing to avoid text truncation */
QPushButton {
    background-color: #2563EB;
    color: #FFFFFF;
    border: 1px solid transparent;
    padding: 6px 14px;
    border-radius: 6px;
    font-weight: 600;
    font-size: 12.5px;
    min-height: 24px;
}
QPushButton:hover {
    background-color: #1D4ED8;
}
QPushButton:pressed {
    background-color: #1E40AF;
}
QPushButton:disabled {
    background-color: #E2E8F0;
    color: #94A3B8;
    border-color: #CBD5E1;
}

QPushButton#PrimaryBtn {
    background-color: #2563EB;
    color: #FFFFFF;
    border: none;
}
QPushButton#PrimaryBtn:hover {
    background-color: #1D4ED8;
}

QPushButton#SecondaryBtn {
    background-color: #FFFFFF;
    color: #1E293B;
    border: 1px solid #CBD5E1;
}
QPushButton#SecondaryBtn:hover {
    background-color: #F8FAFC;
    border-color: #94A3B8;
}

QPushButton#SuccessBtn {
    background-color: #16A34A;
    color: #FFFFFF;
    border: none;
}
QPushButton#SuccessBtn:hover {
    background-color: #15803D;
}

QPushButton#DangerBtn {
    background-color: #DC2626;
    color: #FFFFFF;
    border: none;
}
QPushButton#DangerBtn:hover {
    background-color: #B91C1C;
}

/* Action button inside tables - compact padding so text fits perfectly */
QPushButton.TableActionBtn {
    padding: 3px 8px;
    font-size: 11.5px;
    min-height: 22px;
    border-radius: 4px;
}

/* Input Fields */
QLineEdit, QDateEdit, QSpinBox, QDoubleSpinBox, QTextEdit {
    background-color: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 5px 8px;
    color: #1E293B;
    font-size: 13px;
    min-height: 24px;
    selection-background-color: #2563EB;
    selection-color: #FFFFFF;
}

QLineEdit:focus, QDateEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QTextEdit:focus {
    border: 1px solid #2563EB;
}

/* ComboBox - Crisp border, dark text, and explicit downward arrow */
QComboBox {
    background-color: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 4px 28px 4px 10px;
    color: #1E293B;
    font-size: 13px;
    min-height: 24px;
}

QComboBox:focus {
    border: 1px solid #2563EB;
}

QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 24px;
    border-left: 1px solid #CBD5E1;
    border-top-right-radius: 6px;
    border-bottom-right-radius: 6px;
    background-color: #F8FAFC;
}

QComboBox::down-arrow {
    width: 0;
    height: 0;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid #475569;
}

QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    border: 1px solid #CBD5E1;
    selection-background-color: #EFF6FF;
    selection-color: #2563EB;
    outline: none;
    padding: 4px;
}

/* Tables */
QTableWidget {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    gridline-color: #F1F5F9;
    selection-background-color: #EFF6FF;
    selection-color: #1E293B;
    font-size: 12.5px;
}

QHeaderView::section {
    background-color: #F8FAFC;
    color: #334155;
    padding: 8px 10px;
    font-weight: 600;
    font-size: 12px;
    border: none;
    border-bottom: 1px solid #CBD5E1;
    border-right: 1px solid #F1F5F9;
}

QTableWidget::item {
    padding: 6px 8px;
    border-bottom: 1px solid #F8FAFC;
}

QTableWidget::item:selected {
    background-color: #EFF6FF;
    color: #1E293B;
}

/* Tabs */
QTabWidget::pane {
    border: 1px solid #CBD5E1;
    background-color: #FFFFFF;
    border-radius: 6px;
    top: -1px;
}

QTabBar::tab {
    background-color: #F1F5F9;
    color: #64748B;
    padding: 8px 16px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    margin-right: 3px;
    font-weight: 600;
    font-size: 12.5px;
}

QTabBar::tab:selected {
    background-color: #FFFFFF;
    color: #2563EB;
    border: 1px solid #CBD5E1;
    border-bottom: 2px solid #2563EB;
}

QTabBar::tab:hover:!selected {
    background-color: #E2E8F0;
    color: #1E293B;
}

/* Radio Buttons */
QRadioButton {
    spacing: 8px;
    font-size: 13px;
    color: #1E293B;
    font-weight: 500;
}
QRadioButton::indicator {
    width: 16px;
    height: 16px;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    background: #FFFFFF;
}
QRadioButton::indicator:checked {
    border: 4px solid #2563EB;
    background: #FFFFFF;
}

/* Checkboxes */
QCheckBox {
    spacing: 8px;
    font-size: 13px;
    color: #1E293B;
}

QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 1px solid #CBD5E1;
    border-radius: 4px;
    background: #FFFFFF;
}

QCheckBox::indicator:checked {
    background-color: #2563EB;
    border-color: #2563EB;
}
"""
