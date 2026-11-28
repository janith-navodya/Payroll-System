"""
Backup and Recovery Management View.
Instant offline SQLite database backup creation, compressed ZIP snapshots,
integrity verification, and one-click database restoration.
"""

from pathlib import Path
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QMessageBox, QFileDialog, QInputDialog
)
from PySide6.QtCore import Qt
from ...core.config import BACKUP_DIR
from ...services.backup_service import BackupService


class BackupRecoveryView(QWidget):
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
        lbl_title = QLabel("Database Backup & Disaster Recovery")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: 700; color: #1B365D;")
        lbl_sub = QLabel("Offline SQLite online backups, compressed ZIP snapshots, archive verification, and restore")
        lbl_sub.setStyleSheet("font-size: 12px; color: #64748B;")
        v_title.addWidget(lbl_title)
        v_title.addWidget(lbl_sub)
        h_bar.addLayout(v_title)
        h_bar.addStretch()

        btn_backup = QPushButton("💾 Create Backup Snapshot Now")
        btn_backup.setStyleSheet("background-color: #10B981; font-size: 13px; padding: 9px 20px; font-weight: 700;")
        btn_backup.clicked.connect(self.create_backup)
        h_bar.addWidget(btn_backup)

        btn_restore = QPushButton("↻ Restore from Backup File")
        btn_restore.setObjectName("DangerBtn")
        btn_restore.clicked.connect(self.restore_backup)
        h_bar.addWidget(btn_restore)

        layout.addLayout(h_bar)

        # History Table
        lbl_hist = QLabel("Backup History & Archive Integrity")
        lbl_hist.setStyleSheet("font-size: 14px; font-weight: 700; color: #1B365D;")
        layout.addWidget(lbl_hist)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "ID", "Backup Date & Time", "Archive File Path", "File Size", "Type", "Status"
        ])
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        for col in [0, 1, 3, 4, 5]:
            self.table.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeToContents)
        layout.addWidget(self.table)

        self.load_history()

    def load_history(self):
        history = BackupService.get_backup_history()
        self.table.setRowCount(0)
        for h in history:
            row = self.table.rowCount()
            self.table.insertRow(row)

            self.table.setItem(row, 0, QTableWidgetItem(str(h["id"])))
            self.table.setItem(row, 1, QTableWidgetItem(str(h["backup_date"])))
            self.table.setItem(row, 2, QTableWidgetItem(str(h["backup_path"])))

            size_kb = (h["file_size_bytes"] or 0) / 1024.0
            self.table.setItem(row, 3, QTableWidgetItem(f"{size_kb:.1f} KB"))
            self.table.setItem(row, 4, QTableWidgetItem(h.get("backup_type") or "Manual"))

            lbl_st = QLabel(h.get("status") or "Success")
            lbl_st.setAlignment(Qt.AlignCenter)
            lbl_st.setObjectName("BadgeSuccess")
            self.table.setCellWidget(row, 5, lbl_st)

    def create_backup(self):
        note, ok = QInputDialog.getText(self, "Backup Note", "Enter optional backup description / note:")
        if not ok:
            return
        try:
            path = BackupService.create_backup(backup_type="Manual", notes=note)
            QMessageBox.information(self, "Backup Created", f"Encrypted snapshot created successfully:\n\n{path}")
            self.load_history()
        except Exception as e:
            QMessageBox.critical(self, "Backup Error", str(e))

    def restore_backup(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Backup Archive to Restore", str(BACKUP_DIR), "ZIP Archives (*.zip)")
        if not file_path:
            return

        confirm = QMessageBox.warning(
            self,
            "Confirm Database Restoration",
            "CRITICAL: Restoring will overwrite the current SQLite database with the selected snapshot. "
            "Any unsaved modifications since the backup will be replaced. Proceed?",
            QMessageBox.Yes | QMessageBox.No
        )
        if confirm == QMessageBox.Yes:
            try:
                BackupService.restore_database(Path(file_path))
                QMessageBox.information(self, "Restoration Complete", "Database restored successfully. Changes are now active.")
                self.load_history()
            except Exception as e:
                QMessageBox.critical(self, "Restoration Failed", str(e))
