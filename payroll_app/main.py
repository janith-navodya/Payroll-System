"""
Application Entry Point for Sri Lankan Payroll & HR Management System.
Initializes the SQLite database, validates data integrity, applies enterprise theme,
and launches the PySide6 desktop application in maximized window mode.
"""

import sys
import os
from pathlib import Path

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon

from payroll_app.core.config import APP_NAME, APP_VERSION, APPDATA_DIR
from payroll_app.database.seed_data import initialize_database
from payroll_app.core.security import UserSession
from payroll_app.ui.theme import ThemeManager, APP_STYLESHEET
from payroll_app.ui.main_window import MainWindow


def main():
    # 1. Initialize SQLite Database & Seeding
    print("[INIT] Initializing local SQLite database and statutory tables...")
    initialize_database()

    # 2. Set default administrative session
    UserSession.set_user({
        "username": "admin",
        "full_name": "System Administrator",
        "role": "Administrator"
    })

    # 3. Create PySide6 Desktop Application
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setStyleSheet(ThemeManager.get_stylesheet())

    # 4. Launch Main Window in Maximized Mode
    window = MainWindow()
    window.showMaximized()

    print("[SUCCESS] Sri Lankan Payroll & HR Management System started successfully in offline mode.")
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
