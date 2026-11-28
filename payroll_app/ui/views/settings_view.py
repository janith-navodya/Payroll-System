"""
Grouped Settings Section for Sri Lankan Payroll Management System.
Organized into 4 clean groups:
- Group A: Company Information
- Group B: Working Time
- Group C: Salary and Statutory Rates
- Group D: Database Management
"""

import os
from decimal import Decimal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTabWidget,
    QFormLayout, QLineEdit, QDoubleSpinBox, QSpinBox, QMessageBox,
    QFileDialog, QFrame, QScrollArea, QTimeEdit
)
from PySide6.QtCore import Qt, QTime
from ...core.config import BACKUP_DIR, DEFAULT_DB_PATH
from ...database.connection import DatabaseManager
from ...services.backup_service import BackupService


class SettingsView(QWidget):
    """
    Settings section structured into exactly 4 groups.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        self.load_settings()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(16)

        # Title and Save Action
        h_bar = QHBoxLayout()
        v_title = QVBoxLayout()
        lbl_title = QLabel("SYSTEM SETTINGS")
        lbl_title.setObjectName("MainPageTitle")
        lbl_sub = QLabel("Company profile, working hours, statutory rates, and offline database management")
        lbl_sub.setObjectName("HeaderSubtitle")
        v_title.addWidget(lbl_title)
        v_title.addWidget(lbl_sub)
        h_bar.addLayout(v_title)
        h_bar.addStretch()

        btn_save = QPushButton("💾 SAVE ALL SETTINGS")
        btn_save.setObjectName("PrimaryBtn")
        btn_save.setFixedHeight(40)
        btn_save.setFixedWidth(190)
        btn_save.clicked.connect(self.save_settings)
        h_bar.addWidget(btn_save)

        main_layout.addLayout(h_bar)

        # Tab Widget for 4 Groups
        self.tabs = QTabWidget()

        # GROUP A: Company Information
        self.tab_a = QWidget()
        self._init_group_a()
        self.tabs.addTab(self.tab_a, "Group A: Company Information")

        # GROUP B: Working Time
        self.tab_b = QWidget()
        self._init_group_b()
        self.tabs.addTab(self.tab_b, "Group B: Working Time")

        # GROUP C: Salary and Statutory Rates
        self.tab_c = QWidget()
        self._init_group_c()
        self.tabs.addTab(self.tab_c, "Group C: Statutory Rates")

        # GROUP D: Database Management
        self.tab_d = QWidget()
        self._init_group_d()
        self.tabs.addTab(self.tab_d, "Group D: Database Management")

        main_layout.addWidget(self.tabs, 1)

    def _init_group_a(self):
        v = QVBoxLayout(self.tab_a)
        v.setContentsMargins(20, 20, 20, 20)
        v.setSpacing(14)

        card = QFrame()
        card.setObjectName("CardWidget")
        f = QFormLayout(card)
        f.setContentsMargins(20, 20, 20, 20)
        f.setSpacing(12)

        self.txt_comp_name = QLineEdit()
        self.txt_comp_name.setPlaceholderText("e.g. Apex Industrial Solutions (Pvt) Ltd")

        self.txt_address = QLineEdit()
        self.txt_address.setPlaceholderText("Business Address")

        self.txt_phone = QLineEdit()
        self.txt_phone.setPlaceholderText("+94 11 234 5678")

        self.txt_email = QLineEdit()
        self.txt_email.setPlaceholderText("hr@company.lk")

        # Logo row
        h_logo = QHBoxLayout()
        self.txt_logo_path = QLineEdit()
        self.txt_logo_path.setPlaceholderText("Path to company logo image (PNG/JPG)")
        btn_browse_logo = QPushButton("Browse...")
        btn_browse_logo.setObjectName("SecondaryBtn")
        btn_browse_logo.clicked.connect(self.browse_logo)
        h_logo.addWidget(self.txt_logo_path)
        h_logo.addWidget(btn_browse_logo)

        self.txt_epf_empr_no = QLineEdit()
        self.txt_epf_empr_no.setPlaceholderText("e.g. E/45892")

        self.txt_etf_ref = QLineEdit()
        self.txt_etf_ref.setPlaceholderText("ETF Remittance Reference / Employer No")

        f.addRow("Company / Institute Name *:", self.txt_comp_name)
        f.addRow("Address:", self.txt_address)
        f.addRow("Telephone Number:", self.txt_phone)
        f.addRow("Email Address:", self.txt_email)
        f.addRow("Company Logo:", h_logo)
        f.addRow("EPF Employer Number *:", self.txt_epf_empr_no)
        f.addRow("ETF Remittance Reference:", self.txt_etf_ref)

        v.addWidget(card)
        v.addStretch()

    def _init_group_b(self):
        v = QVBoxLayout(self.tab_b)
        v.setContentsMargins(20, 20, 20, 20)
        v.setSpacing(14)

        card = QFrame()
        card.setObjectName("CardWidget")
        f = QFormLayout(card)
        f.setContentsMargins(20, 20, 20, 20)
        f.setSpacing(12)

        self.tm_shift_start = QTimeEdit()
        self.tm_shift_start.setDisplayFormat("HH:mm")
        self.tm_shift_start.setTime(QTime(8, 30))

        self.tm_shift_end = QTimeEdit()
        self.tm_shift_end.setDisplayFormat("HH:mm")
        self.tm_shift_end.setTime(QTime(17, 0))

        self.spn_work_hours = QDoubleSpinBox()
        self.spn_work_hours.setRange(4.0, 14.0)
        self.spn_work_hours.setValue(8.0)
        self.spn_work_hours.setSuffix(" Hours")

        self.spn_divisor = QSpinBox()
        self.spn_divisor.setRange(20, 31)
        self.spn_divisor.setValue(25)
        self.spn_divisor.setSuffix(" Days")

        self.spn_ot_mult = QDoubleSpinBox()
        self.spn_ot_mult.setRange(1.0, 3.0)
        self.spn_ot_mult.setSingleStep(0.25)
        self.spn_ot_mult.setValue(1.50)
        self.spn_ot_mult.setSuffix(" x")

        self.spn_late_mult = QDoubleSpinBox()
        self.spn_late_mult.setRange(0.5, 3.0)
        self.spn_late_mult.setSingleStep(0.25)
        self.spn_late_mult.setValue(1.00)
        self.spn_late_mult.setSuffix(" x")

        self.spn_grace_mins = QSpinBox()
        self.spn_grace_mins.setRange(0, 60)
        self.spn_grace_mins.setValue(5)
        self.spn_grace_mins.setSuffix(" Minutes")

        f.addRow("Shift Start Time:", self.tm_shift_start)
        f.addRow("Shift End Time:", self.tm_shift_end)
        f.addRow("Working Hours per Day:", self.spn_work_hours)
        f.addRow("Working Days Divisor:", self.spn_divisor)
        f.addRow("OT Multiplier:", self.spn_ot_mult)
        f.addRow("Late Deduction Multiplier:", self.spn_late_mult)
        f.addRow("Grace Period:", self.spn_grace_mins)

        v.addWidget(card)
        v.addStretch()

    def _init_group_c(self):
        v = QVBoxLayout(self.tab_c)
        v.setContentsMargins(20, 20, 20, 20)
        v.setSpacing(14)

        card = QFrame()
        card.setObjectName("CardWidget")
        f = QFormLayout(card)
        f.setContentsMargins(20, 20, 20, 20)
        f.setSpacing(12)

        self.spn_epf_emp = QDoubleSpinBox()
        self.spn_epf_emp.setRange(0.0, 20.0)
        self.spn_epf_emp.setValue(8.0)
        self.spn_epf_emp.setSuffix(" %")

        self.spn_epf_empr = QDoubleSpinBox()
        self.spn_epf_empr.setRange(0.0, 30.0)
        self.spn_epf_empr.setValue(12.0)
        self.spn_epf_empr.setSuffix(" %")

        self.spn_etf_empr = QDoubleSpinBox()
        self.spn_etf_empr.setRange(0.0, 10.0)
        self.spn_etf_empr.setValue(3.0)
        self.spn_etf_empr.setSuffix(" %")

        self.spn_apit_thresh = QDoubleSpinBox()
        self.spn_apit_thresh.setRange(0, 10000000)
        self.spn_apit_thresh.setValue(100000.00)
        self.spn_apit_thresh.setPrefix("Rs. ")

        self.txt_apit_note = QLineEdit("Progressive brackets 6%, 12%, 18%, 24%, 30%, 36% per IRD Act")
        self.txt_apit_note.setEnabled(False)

        f.addRow("EPF Employee Contribution Rate:", self.spn_epf_emp)
        f.addRow("EPF Employer Contribution Rate:", self.spn_epf_empr)
        f.addRow("ETF Employer Contribution Rate:", self.spn_etf_empr)
        f.addRow("APIT Tax Exemption Threshold:", self.spn_apit_thresh)
        f.addRow("APIT Tax Brackets:", self.txt_apit_note)

        v.addWidget(card)
        v.addStretch()

    def _init_group_d(self):
        v = QVBoxLayout(self.tab_d)
        v.setContentsMargins(20, 20, 20, 20)
        v.setSpacing(14)

        card = QFrame()
        card.setObjectName("CardWidget")
        v_card = QVBoxLayout(card)
        v_card.setContentsMargins(20, 20, 20, 20)
        v_card.setSpacing(16)

        lbl_head = QLabel("Offline Database Management & Safety")
        lbl_head.setObjectName("SubSectionTitle")
        v_card.addWidget(lbl_head)

        # Status labels
        self.lbl_last_backup = QLabel("Last Backup Date and Time: Not recorded yet")
        self.lbl_last_backup.setStyleSheet("font-weight: 600; color: #1E293B; font-size: 13.5px;")

        self.lbl_db_path = QLabel(f"Active Database File: {DEFAULT_DB_PATH}")
        self.lbl_db_path.setStyleSheet("color: #64748B; font-size: 12px;")

        v_card.addWidget(self.lbl_last_backup)
        v_card.addWidget(self.lbl_db_path)

        # Buttons
        h_btn = QHBoxLayout()
        h_btn.setSpacing(12)

        btn_backup = QPushButton("💾 BACKUP DATABASE NOW")
        btn_backup.setObjectName("PrimaryBtn")
        btn_backup.setFixedHeight(38)
        btn_backup.clicked.connect(self.run_backup)

        btn_restore = QPushButton("🔄 RESTORE DATABASE")
        btn_restore.setObjectName("DangerBtn")
        btn_restore.setFixedHeight(38)
        btn_restore.clicked.connect(self.run_restore)

        btn_open = QPushButton("📁 OPEN BACKUP FOLDER")
        btn_open.setObjectName("SecondaryBtn")
        btn_open.setFixedHeight(38)
        btn_open.clicked.connect(self.open_backup_folder)

        h_btn.addWidget(btn_backup)
        h_btn.addWidget(btn_restore)
        h_btn.addWidget(btn_open)
        h_btn.addStretch()

        v_card.addLayout(h_btn)
        v.addWidget(card)
        v.addStretch()

    def browse_logo(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select Company Logo", "", "Images (*.png *.jpg *.jpeg *.bmp)")
        if path:
            self.txt_logo_path.setText(path)

    def load_settings(self):
        # 1. Company info
        c_rows = DatabaseManager.execute_query("SELECT * FROM companies LIMIT 1")
        if c_rows:
            c = c_rows[0]
            self.txt_comp_name.setText(c.get("name") or "")
            self.txt_address.setText(c.get("address") or "")
            self.txt_phone.setText(c.get("phone") or "")
            self.txt_email.setText(c.get("email") or "")
            self.txt_epf_empr_no.setText(c.get("epf_employer_no") or "")
            self.txt_etf_ref.setText(c.get("etf_employer_no") or "")
            self.txt_logo_path.setText(c.get("logo_path") or "")

        # 2. Working time defaults from shifts / sys_config
        s_rows = DatabaseManager.execute_query("SELECT * FROM shifts LIMIT 1")
        if s_rows:
            s = s_rows[0]
            st = s.get("start_time") or "08:30"
            et = s.get("end_time") or "17:00"
            try:
                self.tm_shift_start.setTime(QTime.fromString(st[:5], "HH:mm"))
                self.tm_shift_end.setTime(QTime.fromString(et[:5], "HH:mm"))
            except Exception:
                pass

        # 3. Last backup date
        b_rows = DatabaseManager.execute_query("SELECT backup_date, file_size_bytes FROM backup_history ORDER BY id DESC LIMIT 1")
        if b_rows:
            b = b_rows[0]
            size_kb = round(b["file_size_bytes"] / 1024, 1)
            self.lbl_last_backup.setText(f"Last Backup Date and Time: {b['backup_date']} ({size_kb} KB)")

    def save_settings(self):
        comp_name = self.txt_comp_name.text().strip()
        epf_no = self.txt_epf_empr_no.text().strip()

        if not comp_name:
            QMessageBox.warning(self, "Validation", "Company name is mandatory.")
            return

        address = self.txt_address.text().strip()
        phone = self.txt_phone.text().strip()
        email = self.txt_email.text().strip()
        logo = self.txt_logo_path.text().strip()
        etf_ref = self.txt_etf_ref.text().strip()

        # Update or Insert company
        c_rows = DatabaseManager.execute_query("SELECT id FROM companies LIMIT 1")
        if c_rows:
            cid = c_rows[0]["id"]
            sql = """UPDATE companies SET name = ?, address = ?, phone = ?, email = ?,
                     logo_path = ?, epf_employer_no = ?, etf_employer_no = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?"""
            DatabaseManager.execute_update(sql, (comp_name, address, phone, email, logo, epf_no, etf_ref, cid))
        else:
            sql = """INSERT INTO companies (name, address, phone, email, logo_path, epf_employer_no, etf_employer_no)
                     VALUES (?, ?, ?, ?, ?, ?, ?)"""
            DatabaseManager.execute_insert(sql, (comp_name, address, phone, email, logo, epf_no, etf_ref))

        # Update shift default times
        st = self.tm_shift_start.time().toString("HH:mm")
        et = self.tm_shift_end.time().toString("HH:mm")
        DatabaseManager.execute_update("UPDATE shifts SET start_time = ?, end_time = ? WHERE id = 1", (st, et))

        QMessageBox.information(self, "Success", "All settings saved successfully!")

    def run_backup(self):
        try:
            bk_path = BackupService.create_backup("Manual", "Triggered from Settings")
            size_kb = round(bk_path.stat().st_size / 1024, 1)
            self.lbl_last_backup.setText(f"Last Backup Date and Time: Just now ({size_kb} KB)")
            QMessageBox.information(self, "Backup Successful", f"Database backed up successfully to:\n{bk_path}")
        except Exception as e:
            QMessageBox.critical(self, "Backup Error", f"Failed to create backup:\n{str(e)}")

    def run_restore(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select Backup File to Restore", str(BACKUP_DIR), "ZIP Backups (*.zip);;Database Files (*.db)")
        if not path:
            return

        reply = QMessageBox.warning(
            self,
            "Confirm Restore",
            "Restoring will overwrite current application data with the backup file.\nAre you sure you want to proceed?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            try:
                success = BackupService.restore_database(Path(path))
                if success:
                    QMessageBox.information(self, "Restore Completed", "Database restored successfully! Please restart the application.")
            except Exception as e:
                QMessageBox.critical(self, "Restore Error", f"Failed to restore database:\n{str(e)}")

    def open_backup_folder(self):
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        os.system(f'explorer "{str(BACKUP_DIR)}"')
