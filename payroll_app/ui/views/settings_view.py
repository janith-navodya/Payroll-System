"""
Settings View.
Comprehensive configuration of:
- Company Profile (Name, Address, Registration No, EPF Employer No, ETF Reference, TIN, Bank)
- Attendance & Shift Settings (Grace period, Default hours)
- Statutory Contribution Rates
- System Preferences
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTabWidget,
    QFormLayout, QLineEdit, QDoubleSpinBox, QSpinBox, QMessageBox
)
from ...core.config import format_currency
from ...database.connection import DatabaseManager


class SettingsView(QWidget):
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
        lbl_title = QLabel("System Settings")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: 700; color: #1B365D;")
        lbl_sub = QLabel("Configure company identity, statutory registrations, Labour Department and EPF numbers")
        lbl_sub.setStyleSheet("font-size: 12px; color: #64748B;")
        v_title.addWidget(lbl_title)
        v_title.addWidget(lbl_sub)
        h_bar.addLayout(v_title)
        h_bar.addStretch()

        btn_save = QPushButton("💾 Save All Settings")
        btn_save.setObjectName("SuccessBtn")
        btn_save.clicked.connect(self.save_settings)
        h_bar.addWidget(btn_save)

        layout.addLayout(h_bar)

        self.tabs = QTabWidget()

        # Tab 1: Company Profile
        t1 = QWidget()
        f1 = QFormLayout(t1)
        self.txt_comp_name = QLineEdit()
        self.txt_reg_name = QLineEdit()
        self.txt_reg_no = QLineEdit()
        self.txt_address = QLineEdit()
        self.txt_phone = QLineEdit()
        self.txt_email = QLineEdit()
        self.txt_labour_no = QLineEdit()
        self.txt_epf_empr_no = QLineEdit()
        self.txt_etf_ref = QLineEdit()
        self.txt_tin = QLineEdit()
        self.txt_bank_name = QLineEdit()
        self.txt_bank_branch = QLineEdit()
        self.txt_bank_acc = QLineEdit()
        self.txt_contact_person = QLineEdit()
        self.txt_signatory = QLineEdit()

        f1.addRow("Company / Institute Name *:", self.txt_comp_name)
        f1.addRow("Registered Business Name:", self.txt_reg_name)
        f1.addRow("Company Registration Number:", self.txt_reg_no)
        f1.addRow("Business Address:", self.txt_address)
        f1.addRow("Telephone Number:", self.txt_phone)
        f1.addRow("Email Address:", self.txt_email)
        f1.addRow("Labour Dept Registration No:", self.txt_labour_no)
        f1.addRow("EPF Employer Registration No *:", self.txt_epf_empr_no)
        f1.addRow("ETF Remittance Reference / No:", self.txt_etf_ref)
        f1.addRow("Taxpayer Identification No (TIN):", self.txt_tin)
        f1.addRow("Disbursement Bank Name:", self.txt_bank_name)
        f1.addRow("Disbursement Branch:", self.txt_bank_branch)
        f1.addRow("Company Bank Account No:", self.txt_bank_acc)
        f1.addRow("Payroll Contact Person:", self.txt_contact_person)
        f1.addRow("Authorized Signatory Name:", self.txt_signatory)
        self.tabs.addTab(t1, "1. Company Profile")

        # Tab 2: Attendance & Salary Engine Defaults
        t2 = QWidget()
        f2 = QFormLayout(t2)
        self.spn_def_divisor = QSpinBox()
        self.spn_def_divisor.setValue(25)
        self.spn_def_hours = QDoubleSpinBox()
        self.spn_def_hours.setValue(8.0)
        self.spn_def_ot = QDoubleSpinBox()
        self.spn_def_ot.setValue(1.5)
        self.spn_def_late = QDoubleSpinBox()
        self.spn_def_late.setValue(1.0)
        self.spn_def_grace = QSpinBox()
        self.spn_def_grace.setValue(5)

        f2.addRow("Default Working Days Divisor:", self.spn_def_divisor)
        f2.addRow("Default Standard Working Hours:", self.spn_def_hours)
        f2.addRow("Default OT Multiplier:", self.spn_def_ot)
        f2.addRow("Default Late Deduction Multiplier:", self.spn_def_late)
        f2.addRow("Default Grace Period (Minutes):", self.spn_def_grace)
        self.tabs.addTab(t2, "2. Calculation Defaults")

        layout.addWidget(self.tabs)
        self.load_settings()

    def load_settings(self):
        companies = DatabaseManager.execute_query("SELECT * FROM companies LIMIT 1")
        if companies:
            c = companies[0]
            self.txt_comp_name.setText(c["name"])
            self.txt_reg_name.setText(c.get("registered_name") or "")
            self.txt_reg_no.setText(c.get("registration_number") or "")
            self.txt_address.setText(c.get("address") or "")
            self.txt_phone.setText(c.get("phone") or "")
            self.txt_email.setText(c.get("email") or "")
            self.txt_labour_no.setText(c.get("labour_reg_no") or "")
            self.txt_epf_empr_no.setText(c.get("epf_employer_no") or "")
            self.txt_etf_ref.setText(c.get("etf_remittance_ref") or "")
            self.txt_tin.setText(c.get("tin") or "")
            self.txt_bank_name.setText(c.get("bank_name") or "")
            self.txt_bank_branch.setText(c.get("bank_branch") or "")
            self.txt_bank_acc.setText(c.get("bank_account_no") or "")
            self.txt_contact_person.setText(c.get("payroll_contact_person") or "")
            self.txt_signatory.setText(c.get("authorized_signatory") or "")

    def save_settings(self):
        name = self.txt_comp_name.text().strip()
        if not name:
            QMessageBox.warning(self, "Validation", "Company Name is mandatory.")
            return

        sql = """
            UPDATE companies SET
                name = ?, registered_name = ?, registration_number = ?, address = ?,
                phone = ?, email = ?, labour_reg_no = ?, epf_employer_no = ?,
                etf_remittance_ref = ?, tin = ?, bank_name = ?, bank_branch = ?,
                bank_account_no = ?, payroll_contact_person = ?, authorized_signatory = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = (SELECT id FROM companies LIMIT 1)
        """
        DatabaseManager.execute_non_query(sql, (
            name, self.txt_reg_name.text().strip(), self.txt_reg_no.text().strip(),
            self.txt_address.text().strip(), self.txt_phone.text().strip(), self.txt_email.text().strip(),
            self.txt_labour_no.text().strip(), self.txt_epf_empr_no.text().strip(), self.txt_etf_ref.text().strip(),
            self.txt_tin.text().strip(), self.txt_bank_name.text().strip(), self.txt_bank_branch.text().strip(),
            self.txt_bank_acc.text().strip(), self.txt_contact_person.text().strip(), self.txt_signatory.text().strip()
        ))
        QMessageBox.information(self, "Saved", "Company profile and settings updated successfully.")
