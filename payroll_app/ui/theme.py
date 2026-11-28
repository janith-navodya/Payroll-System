"""
Modern Enterprise Theme and QSS Stylesheets for PySide6.
Features clean typography, responsive sidebar styling, rounded cards,
custom scrollbars, badges, and intuitive status indicators.
"""

# Color Palette
COLOR_PRIMARY = "#1B365D"       # Deep Navy Blue
COLOR_PRIMARY_HOVER = "#244A7F"
COLOR_SECONDARY = "#2E75B6"     # Slate Royal Blue
COLOR_ACCENT = "#0D9488"        # Teal
COLOR_BG_MAIN = "#F8FAFC"       # Light Slate Background
COLOR_BG_CARD = "#FFFFFF"       # Crisp White Card
COLOR_TEXT_MAIN = "#1E293B"     # Dark Slate Text
COLOR_TEXT_MUTED = "#64748B"    # Muted Gray
COLOR_BORDER = "#E2E8F0"        # Subtle Border
COLOR_SUCCESS = "#10B981"       # Emerald
COLOR_WARNING = "#F59E0B"       # Amber
COLOR_DANGER = "#EF4444"        # Crimson
COLOR_SIDEBAR_BG = "#0F172A"     # Dark Slate Charcoal
COLOR_SIDEBAR_HOVER = "#1E293B"
COLOR_SIDEBAR_ACTIVE = "#1B365D"
COLOR_SIDEBAR_TEXT = "#94A3B8"
COLOR_SIDEBAR_TEXT_ACTIVE = "#38BDF8"

APP_STYLESHEET = """
/* Global Application Styles */
QWidget {
    font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
    font-size: 13px;
    color: #1E293B;
}

QMainWindow, QDialog {
    background-color: #F8FAFC;
}

/* ScrollBars */
QScrollBar:vertical {
    border: none;
    background: #F1F5F9;
    width: 8px;
    margin: 0px 0px 0px 0px;
    border-radius: 4px;
}
QScrollBar::handle:vertical {
    background: #CBD5E1;
    min-height: 25px;
    border-radius: 4px;
}
QScrollBar::handle:vertical:hover {
    background: #94A3B8;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

/* Sidebar Navigation */
#SidebarContainer {
    background-color: #0F172A;
    border-right: 1px solid #1E293B;
}

#SidebarLogoArea {
    padding: 16px 14px;
    background-color: #0B1120;
    border-bottom: 1px solid #1E293B;
}

#SidebarTitle {
    color: #F8FAFC;
    font-size: 15px;
    font-weight: 700;
}

#SidebarSubtitle {
    color: #38BDF8;
    font-size: 11px;
    font-weight: 600;
}

QListWidget#SidebarList {
    background-color: transparent;
    border: none;
    outline: none;
    padding: 6px;
}

QListWidget#SidebarList::item {
    color: #94A3B8;
    padding: 9px 12px;
    border-radius: 6px;
    margin-bottom: 2px;
    font-weight: 500;
    font-size: 12.5px;
}

QListWidget#SidebarList::item:hover {
    background-color: #1E293B;
    color: #F8FAFC;
}

QListWidget#SidebarList::item:selected {
    background-color: #1B365D;
    color: #38BDF8;
    font-weight: 600;
    border-left: 3px solid #38BDF8;
}

/* Top Header Bar */
#TopHeaderBar {
    background-color: #FFFFFF;
    border-bottom: 1px solid #E2E8F0;
    padding: 8px 20px;
}

#HeaderTitle {
    font-size: 17px;
    font-weight: 700;
    color: #1B365D;
}

#HeaderSubtitle {
    font-size: 11.5px;
    color: #64748B;
}

/* Cards & Containers */
.CardWidget {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 16px;
}

/* KPI Stat Cards */
#KpiCard {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 14px 16px;
}
#KpiCard:hover {
    border-color: #CBD5E1;
}
#KpiLabel {
    font-size: 11.5px;
    font-weight: 600;
    color: #64748B;
    text-transform: uppercase;
}
#KpiValue {
    font-size: 20px;
    font-weight: 700;
    color: #1B365D;
    margin-top: 4px;
}

/* Tables */
QTableWidget {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    gridline-color: #F1F5F9;
    selection-background-color: #E0E7FF;
    selection-color: #1E293B;
}

QHeaderView::section {
    background-color: #F8FAFC;
    color: #475569;
    padding: 8px 10px;
    font-weight: 600;
    font-size: 12px;
    border: none;
    border-bottom: 1px solid #E2E8F0;
    border-right: 1px solid #F1F5F9;
}

QTableWidget::item {
    padding: 6px 10px;
    border-bottom: 1px solid #F8FAFC;
}

/* Buttons */
QPushButton {
    background-color: #1B365D;
    color: #FFFFFF;
    border: none;
    padding: 7px 16px;
    border-radius: 6px;
    font-weight: 600;
    font-size: 12.5px;
}

QPushButton:hover {
    background-color: #244A7F;
}

QPushButton:pressed {
    background-color: #152A4A;
}

QPushButton:disabled {
    background-color: #CBD5E1;
    color: #94A3B8;
}

QPushButton#SecondaryBtn {
    background-color: #F1F5F9;
    color: #334155;
    border: 1px solid #CBD5E1;
}
QPushButton#SecondaryBtn:hover {
    background-color: #E2E8F0;
}

QPushButton#SuccessBtn {
    background-color: #10B981;
}
QPushButton#SuccessBtn:hover {
    background-color: #059669;
}

QPushButton#DangerBtn {
    background-color: #EF4444;
}
QPushButton#DangerBtn:hover {
    background-color: #DC2626;
}

/* Inputs & Form Fields */
QLineEdit, QComboBox, QDateEdit, QSpinBox, QDoubleSpinBox {
    background-color: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 12.5px;
    color: #1E293B;
}

QLineEdit:focus, QComboBox:focus, QDateEdit:focus {
    border-color: #2E75B6;
    outline: none;
}

QComboBox::drop-down {
    border: none;
    padding-right: 8px;
}

/* Badges */
QLabel#BadgeSuccess {
    background-color: #D1FAE5;
    color: #065F46;
    border-radius: 10px;
    padding: 2px 8px;
    font-size: 11px;
    font-weight: 600;
}

QLabel#BadgeWarning {
    background-color: #FEF3C7;
    color: #92400E;
    border-radius: 10px;
    padding: 2px 8px;
    font-size: 11px;
    font-weight: 600;
}

QLabel#BadgeDanger {
    background-color: #FEE2E2;
    color: #991B1B;
    border-radius: 10px;
    padding: 2px 8px;
    font-size: 11px;
    font-weight: 600;
}
"""
