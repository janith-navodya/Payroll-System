"""
All-in-One Salary & Payroll Section for Sri Lankan Payroll Management System.
Unifies Calculation, Bonuses, Allowances, Advances, Loans, Deductions,
EPF (8%/12%), ETF (3%), Finalization, and Excel export in a single interface.
"""

from decimal import Decimal
from datetime import date, datetime, timedelta
from typing import Optional, List, Dict, Any

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QFrame,
    QTabWidget, QDialog, QFormLayout, QLineEdit, QDoubleSpinBox, QDateEdit,
    QFileDialog, QSpinBox
)
from PySide6.QtCore import Qt, QDate
from ...core.config import format_currency
from ...engines.salary_engine import round_currency, to_decimal
from ...database.connection import DatabaseManager
from ...services.payroll_service import PayrollService
from ...services.loan_service import LoanService
from ...services.excel_report_service import ExcelReportService
from ...core.security import UserSession


class AddBonusAllowanceDialog(QDialog):
    """Add bonus or allowance for an employee."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Bonus / Allowance")
        self.resize(450, 320)
        self.init_ui()

    def init_ui(self):
        v = QVBoxLayout(self)
        v.setContentsMargins(20, 20, 20, 20)
        v.setSpacing(14)

        lbl = QLabel("Record Bonus / Allowance")
        lbl.setObjectName("SectionTitle")
        v.addWidget(lbl)

        f = QFormLayout()
        f.setSpacing(10)

        self.cmb_emp = QComboBox()
        emps = DatabaseManager.execute_query(
            "SELECT id, employee_number, full_name FROM employees WHERE employment_status = 'Active' ORDER BY employee_number"
        )
        for e in emps:
            self.cmb_emp.addItem(f"{e['employee_number']} - {e['full_name']}", e["id"])

        self.cmb_cat = QComboBox()
        self.cmb_cat.addItems([
            "Attendance Bonus", "Performance Bonus", "Festival / New Year Bonus",
            "Special Allowance", "Transport Allowance", "Food Allowance", "Other Allowance"
        ])

        self.spn_amount = QDoubleSpinBox()
        self.spn_amount.setRange(0, 10000000)
        self.spn_amount.setPrefix("Rs. ")
        self.spn_amount.setValue(5000.00)

        self.dt_date = QDateEdit(calendarPopup=True)
        self.dt_date.setDate(QDate.currentDate())

        self.txt_remarks = QLineEdit()
        self.txt_remarks.setPlaceholderText("Optional notes/remarks")

        f.addRow("Employee *:", self.cmb_emp)
        f.addRow("Category *:", self.cmb_cat)
        f.addRow("Amount (LKR) *:", self.spn_amount)
        f.addRow("Date *:", self.dt_date)
        f.addRow("Remarks:", self.txt_remarks)
        v.addLayout(f)

        h_btn = QHBoxLayout()
        h_btn.addStretch()
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setObjectName("SecondaryBtn")
        btn_cancel.clicked.connect(self.reject)

        btn_save = QPushButton("Save Entry")
        btn_save.setObjectName("PrimaryBtn")
        btn_save.clicked.connect(self.save_entry)

        h_btn.addWidget(btn_cancel)
        h_btn.addWidget(btn_save)
        v.addLayout(h_btn)

    def save_entry(self):
        emp_id = self.cmb_emp.currentData()
        cat = self.cmb_cat.currentText()
        amt = self.spn_amount.value()
        dt_str = self.dt_date.date().toString("yyyy-MM-dd")
        rem = self.txt_remarks.text().strip()

        is_statutory = 1 if "Allowance" in cat else 0  # Regular allowances subject to EPF
        try:
            sql = """
                INSERT INTO employee_bonuses (
                    employee_id, category_name, amount,
                    bonus_date, is_epf_applicable, is_etf_applicable, is_taxable, description
                ) VALUES (?, ?, ?, ?, ?, ?, 1, ?)
            """
            DatabaseManager.execute_insert(sql, (emp_id, cat, amt, dt_str, is_statutory, is_statutory, rem))
            QMessageBox.information(self, "Success", "Bonus / Allowance recorded successfully.")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to record entry:\n{str(e)}")


class AddAdvanceLoanDialog(QDialog):
    """Add salary advance or loan."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Issue Advance / Loan")
        self.resize(450, 350)
        self.init_ui()

    def init_ui(self):
        v = QVBoxLayout(self)
        v.setContentsMargins(20, 20, 20, 20)
        v.setSpacing(14)

        lbl = QLabel("Issue Advance or Loan")
        lbl.setObjectName("SectionTitle")
        v.addWidget(lbl)

        f = QFormLayout()
        f.setSpacing(10)

        self.cmb_emp = QComboBox()
        emps = DatabaseManager.execute_query(
            "SELECT id, employee_number, full_name FROM employees WHERE employment_status = 'Active' ORDER BY employee_number"
        )
        for e in emps:
            self.cmb_emp.addItem(f"{e['employee_number']} - {e['full_name']}", e["id"])

        self.cmb_type = QComboBox()
        self.cmb_type.addItems(["Salary Advance", "Personal Loan", "Festival Advance", "Distress Loan"])
        self.cmb_type.currentTextChanged.connect(self._on_type_changed)

        self.spn_amount = QDoubleSpinBox()
        self.spn_amount.setRange(0, 10000000)
        self.spn_amount.setPrefix("Rs. ")
        self.spn_amount.setValue(10000.00)
        self.spn_amount.valueChanged.connect(self._recalc_instalment)

        self.spn_instalments = QSpinBox()
        self.spn_instalments.setRange(1, 60)
        self.spn_instalments.setValue(1)
        self.spn_instalments.valueChanged.connect(self._recalc_instalment)

        self.spn_monthly = QDoubleSpinBox()
        self.spn_monthly.setRange(0, 10000000)
        self.spn_monthly.setPrefix("Rs. ")
        self.spn_monthly.setValue(10000.00)

        self.dt_date = QDateEdit(calendarPopup=True)
        self.dt_date.setDate(QDate.currentDate())

        self.txt_remarks = QLineEdit()
        self.txt_remarks.setPlaceholderText("Reference or reason")

        f.addRow("Employee *:", self.cmb_emp)
        f.addRow("Category *:", self.cmb_type)
        f.addRow("Total Amount *:", self.spn_amount)
        f.addRow("Instalments *:", self.spn_instalments)
        f.addRow("Monthly Deduction *:", self.spn_monthly)
        f.addRow("Date *:", self.dt_date)
        f.addRow("Remarks:", self.txt_remarks)
        v.addLayout(f)

        h_btn = QHBoxLayout()
        h_btn.addStretch()
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setObjectName("SecondaryBtn")
        btn_cancel.clicked.connect(self.reject)

        btn_save = QPushButton("Save Entry")
        btn_save.setObjectName("PrimaryBtn")
        btn_save.clicked.connect(self.save_entry)

        h_btn.addWidget(btn_cancel)
        h_btn.addWidget(btn_save)
        v.addLayout(h_btn)

    def _on_type_changed(self, text: str):
        if "Advance" in text:
            self.spn_instalments.setValue(1)
            self.spn_monthly.setValue(self.spn_amount.value())

    def _recalc_instalment(self):
        amt = self.spn_amount.value()
        inst = max(1, self.spn_instalments.value())
        self.spn_monthly.setValue(round(amt / inst, 2))

    def save_entry(self):
        emp_id = self.cmb_emp.currentData()
        l_type = self.cmb_type.currentText()
        amt = Decimal(str(self.spn_amount.value()))
        inst_count = self.spn_instalments.value()
        monthly = Decimal(str(self.spn_monthly.value()))
        l_date = self.dt_date.date().toPython()
        ref = self.txt_remarks.text().strip() or f"{l_type}-{datetime.now().strftime('%y%m%d%H%M')}"

        try:
            LoanService.issue_loan(
                employee_id=emp_id,
                loan_type=l_type,
                loan_reference=ref,
                loan_date=l_date,
                amount=amt,
                monthly_instalment=monthly,
                number_of_instalments=inst_count
            )
            QMessageBox.information(self, "Success", f"{l_type} issued successfully.")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to issue loan/advance:\n{str(e)}")


class CreateCustomPeriodDialog(QDialog):
    """Create a new custom payroll period (e.g. 10 May – 10 June)."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Create Payroll Period")
        self.resize(440, 280)
        self.period_id = None
        self.init_ui()

    def init_ui(self):
        v = QVBoxLayout(self)
        v.setContentsMargins(20, 20, 20, 20)
        v.setSpacing(14)

        lbl = QLabel("New Custom Payroll Period")
        lbl.setObjectName("SectionTitle")
        v.addWidget(lbl)

        f = QFormLayout()
        f.setSpacing(10)

        self.txt_name = QLineEdit()
        self.txt_name.setPlaceholderText("e.g. May 2026 Payroll (10 May - 10 Jun)")

        self.dt_start = QDateEdit(calendarPopup=True)
        self.dt_start.setDate(QDate.currentDate().addDays(-30))

        self.dt_end = QDateEdit(calendarPopup=True)
        self.dt_end.setDate(QDate.currentDate())

        self.spn_divisor = QSpinBox()
        self.spn_divisor.setRange(20, 31)
        self.spn_divisor.setValue(25)

        f.addRow("Period Name *:", self.txt_name)
        f.addRow("Start Date *:", self.dt_start)
        f.addRow("End Date *:", self.dt_end)
        f.addRow("Working Days Divisor:", self.spn_divisor)
        v.addLayout(f)

        h_btn = QHBoxLayout()
        h_btn.addStretch()
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setObjectName("SecondaryBtn")
        btn_cancel.clicked.connect(self.reject)

        btn_create = QPushButton("Create Period")
        btn_create.setObjectName("PrimaryBtn")
        btn_create.clicked.connect(self.create_period)

        h_btn.addWidget(btn_cancel)
        h_btn.addWidget(btn_create)
        v.addLayout(h_btn)

    def create_period(self):
        name = self.txt_name.text().strip()
        start_d = self.dt_start.date().toPython()
        end_d = self.dt_end.date().toPython()

        if not name:
            QMessageBox.warning(self, "Validation", "Please enter a period name.")
            return

        if start_d >= end_d:
            QMessageBox.warning(self, "Validation", "Start date must be before end date.")
            return

        try:
            self.period_id = PayrollService.create_payroll_period(
                name=name,
                start_date=start_d,
                end_date=end_d,
                working_days_divisor=self.spn_divisor.value()
            )
            QMessageBox.information(self, "Success", f"Payroll period '{name}' created successfully!")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to create period:\n{str(e)}")


class SalaryPayrollView(QWidget):
    """
    Unified 6-in-1 Salary & Payroll Section.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_period_id = None
        self.init_ui()
        self.load_periods()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(16)

        # Title
        lbl_head = QLabel("SALARY & PAYROLL MANAGEMENT")
        lbl_head.setObjectName("MainPageTitle")
        main_layout.addWidget(lbl_head)

        # ----------------------------------------------------
        # TOP PERIOD SELECTION BAR
        # ----------------------------------------------------
        period_frame = QFrame()
        period_frame.setObjectName("CardWidget")
        h_p = QHBoxLayout(period_frame)
        h_p.setContentsMargins(16, 12, 16, 12)
        h_p.setSpacing(12)

        lbl_select = QLabel("Select Payroll Period:")
        lbl_select.setStyleSheet("font-weight: 600; color: #1E293B;")
        self.cmb_periods = QComboBox()
        self.cmb_periods.setMinimumWidth(340)
        self.cmb_periods.setMinimumHeight(32)
        self.cmb_periods.currentIndexChanged.connect(self.on_period_changed)

        btn_new_period = QPushButton("+ Custom Period")
        btn_new_period.setObjectName("SecondaryBtn")
        btn_new_period.setMinimumHeight(32)
        btn_new_period.clicked.connect(self.open_new_period_dialog)

        self.lbl_badge = QLabel("DRAFT")
        self.lbl_badge.setStyleSheet("font-weight: 700; padding: 4px 12px; border-radius: 4px; background-color: #FEF3C7; color: #92400E; font-size: 11.5px;")

        h_p.addWidget(lbl_select)
        h_p.addWidget(self.cmb_periods)
        h_p.addWidget(btn_new_period)
        h_p.addWidget(self.lbl_badge)
        h_p.addStretch()

        main_layout.addWidget(period_frame)

        # ----------------------------------------------------
        # TABS:
        # 1. Payroll Calculation & Summary
        # 2. Bonuses & Allowances
        # 3. Advances & Loans
        # ----------------------------------------------------
        self.tabs = QTabWidget()

        # TAB 1: Calculation & Summary
        self.tab_calc = QWidget()
        self._init_tab_calculation()
        self.tabs.addTab(self.tab_calc, "1. Payroll Calculation & Summary")

        # TAB 2: Bonuses & Allowances
        self.tab_bonuses = QWidget()
        self._init_tab_bonuses()
        self.tabs.addTab(self.tab_bonuses, "2. Bonuses & Allowances")

        # TAB 3: Advances & Loans
        self.tab_loans = QWidget()
        self._init_tab_loans()
        self.tabs.addTab(self.tab_loans, "3. Advances & Loans")

        self.tabs.currentChanged.connect(self.on_tab_changed)
        main_layout.addWidget(self.tabs, 1)

    def _init_tab_calculation(self):
        v = QVBoxLayout(self.tab_calc)
        v.setContentsMargins(16, 16, 16, 16)
        v.setSpacing(14)

        # Action Buttons - Clean text without emoji glyph distortions
        h_act = QHBoxLayout()
        h_act.setSpacing(10)

        self.btn_calculate = QPushButton("Calculate Salary")
        self.btn_calculate.setObjectName("PrimaryBtn")
        self.btn_calculate.setFixedHeight(36)
        self.btn_calculate.clicked.connect(self.calculate_payroll)

        self.btn_finalize = QPushButton("Finalize Payroll")
        self.btn_finalize.setObjectName("SuccessBtn")
        self.btn_finalize.setFixedHeight(36)
        self.btn_finalize.clicked.connect(self.finalize_payroll)

        self.btn_reopen = QPushButton("Reopen Period")
        self.btn_reopen.setObjectName("SecondaryBtn")
        self.btn_reopen.setFixedHeight(36)
        self.btn_reopen.clicked.connect(self.reopen_payroll)
        self.btn_reopen.setVisible(False)

        self.btn_export = QPushButton("Export to Excel")
        self.btn_export.setObjectName("SecondaryBtn")
        self.btn_export.setFixedHeight(36)
        self.btn_export.clicked.connect(self.export_excel)

        h_act.addWidget(self.btn_calculate)
        h_act.addWidget(self.btn_finalize)
        h_act.addWidget(self.btn_reopen)
        h_act.addWidget(self.btn_export)
        h_act.addStretch()
        v.addLayout(h_act)

        # Preview Table
        # Columns:
        # - Employee ID, Name, Basic Salary, Late Minutes, Late Deduction, OT Hours, OT Amount,
        #   Bonuses, Allowances, Advance, Loan, Other Deductions, EPF Employee (8%), APIT, Net Salary,
        #   EPF Employer (12%), ETF Employer (3%)
        self.table_calc = QTableWidget()
        self.table_calc.setColumnCount(17)
        self.table_calc.setHorizontalHeaderLabels([
            "Employee ID", "Name", "Basic Salary", "Late (Min)", "Late Ded.",
            "OT Hours", "OT Amount", "Bonuses", "Allowances", "Advance",
            "Loan", "Other Ded.", "EPF Emp (8%)", "APIT", "Net Salary",
            "EPF Empr (12%)", "ETF Empr (3%)"
        ])
        for c in range(17):
            self.table_calc.horizontalHeader().setSectionResizeMode(c, QHeaderView.ResizeToContents)
        self.table_calc.setColumnWidth(1, 230)
        self.table_calc.horizontalHeader().setMinimumSectionSize(75)
        self.table_calc.setAlternatingRowColors(True)
        self.table_calc.verticalHeader().setVisible(False)
        self.table_calc.setSelectionBehavior(QTableWidget.SelectRows)
        v.addWidget(self.table_calc, 1)

        # Bottom Totals Card
        totals_card = QFrame()
        totals_card.setObjectName("CardWidget")
        h_tot = QHBoxLayout(totals_card)
        h_tot.setContentsMargins(14, 10, 14, 10)
        h_tot.setSpacing(16)

        self.lbl_tot_basic = QLabel("Basic: Rs. 0.00")
        self.lbl_tot_ot = QLabel("OT: Rs. 0.00")
        self.lbl_tot_ded = QLabel("Deductions: Rs. 0.00")
        self.lbl_tot_net = QLabel("Net Salary: Rs. 0.00")
        self.lbl_tot_epf8 = QLabel("EPF 8%: Rs. 0.00")
        self.lbl_tot_epf12 = QLabel("EPF 12%: Rs. 0.00")
        self.lbl_tot_etf3 = QLabel("ETF 3%: Rs. 0.00")
        self.lbl_tot_cost = QLabel("Total Employer Cost: Rs. 0.00")

        # Bold prominent styling
        self.lbl_tot_net.setStyleSheet("font-weight: 700; color: #16A34A; font-size: 13.5px;")
        self.lbl_tot_cost.setStyleSheet("font-weight: 700; color: #2563EB; font-size: 13.5px;")

        h_tot.addWidget(self.lbl_tot_basic)
        h_tot.addWidget(self.lbl_tot_ot)
        h_tot.addWidget(self.lbl_tot_ded)
        h_tot.addWidget(self.lbl_tot_net)
        h_tot.addWidget(self.lbl_tot_epf8)
        h_tot.addWidget(self.lbl_tot_epf12)
        h_tot.addWidget(self.lbl_tot_etf3)
        h_tot.addWidget(self.lbl_tot_cost)
        v.addWidget(totals_card)

    def _init_tab_bonuses(self):
        v = QVBoxLayout(self.tab_bonuses)
        v.setContentsMargins(16, 16, 16, 16)
        v.setSpacing(12)

        h_top = QHBoxLayout()
        lbl = QLabel("Bonuses and Allowances for Current Period")
        lbl.setObjectName("SubSectionTitle")
        h_top.addWidget(lbl)
        h_top.addStretch()

        btn_add = QPushButton("+ Add Bonus / Allowance")
        btn_add.setObjectName("PrimaryBtn")
        btn_add.clicked.connect(self.open_add_bonus_dialog)
        h_top.addWidget(btn_add)
        v.addLayout(h_top)

        self.table_bonuses = QTableWidget()
        self.table_bonuses.setColumnCount(6)
        self.table_bonuses.setHorizontalHeaderLabels([
            "Employee ID & Name", "Category", "Amount (LKR)", "Date", "Remarks", "Actions"
        ])
        self.table_bonuses.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table_bonuses.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.table_bonuses.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.table_bonuses.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.table_bonuses.horizontalHeader().setSectionResizeMode(4, QHeaderView.Stretch)
        self.table_bonuses.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeToContents)
        self.table_bonuses.setAlternatingRowColors(True)
        self.table_bonuses.verticalHeader().setVisible(False)
        v.addWidget(self.table_bonuses, 1)

    def _init_tab_loans(self):
        v = QVBoxLayout(self.tab_loans)
        v.setContentsMargins(16, 16, 16, 16)
        v.setSpacing(12)

        h_top = QHBoxLayout()
        lbl = QLabel("Active Salary Advances & Loan Deductions")
        lbl.setObjectName("SubSectionTitle")
        h_top.addWidget(lbl)
        h_top.addStretch()

        btn_add = QPushButton("+ Issue Advance / Loan")
        btn_add.setObjectName("PrimaryBtn")
        btn_add.clicked.connect(self.open_add_loan_dialog)
        h_top.addWidget(btn_add)
        v.addLayout(h_top)

        self.table_loans = QTableWidget()
        self.table_loans.setColumnCount(8)
        self.table_loans.setHorizontalHeaderLabels([
            "Employee ID & Name", "Category", "Original Amount", "Monthly Deduction",
            "Outstanding Balance", "Date Issued", "Status", "Actions"
        ])
        self.table_loans.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        for c in range(1, 8):
            self.table_loans.horizontalHeader().setSectionResizeMode(c, QHeaderView.ResizeToContents)
        self.table_loans.setAlternatingRowColors(True)
        self.table_loans.verticalHeader().setVisible(False)
        v.addWidget(self.table_loans, 1)

    def load_periods(self):
        self.cmb_periods.blockSignals(True)
        self.cmb_periods.clear()
        periods = DatabaseManager.execute_query("SELECT id, name, start_date, end_date, status FROM payroll_periods ORDER BY id DESC")
        for p in periods:
            disp = f"{p['name']} ({p['start_date']} to {p['end_date']})"
            self.cmb_periods.addItem(disp, p["id"])
        self.cmb_periods.blockSignals(False)

        if self.cmb_periods.count() > 0:
            self.cmb_periods.setCurrentIndex(0)
            self.on_period_changed()

    def on_period_changed(self):
        if self.cmb_periods.currentIndex() < 0:
            return
        self.current_period_id = self.cmb_periods.currentData()
        self.load_period_data()

    def on_tab_changed(self, idx: int):
        if idx == 1:
            self.load_bonuses_tab()
        elif idx == 2:
            self.load_loans_tab()
        elif idx == 0:
            self.load_period_data()

    def open_new_period_dialog(self):
        dlg = CreateCustomPeriodDialog(parent=self)
        if dlg.exec() == QDialog.Accepted:
            self.load_periods()

    def open_add_bonus_dialog(self):
        dlg = AddBonusAllowanceDialog(parent=self)
        if dlg.exec() == QDialog.Accepted:
            self.load_bonuses_tab()

    def open_add_loan_dialog(self):
        dlg = AddAdvanceLoanDialog(parent=self)
        if dlg.exec() == QDialog.Accepted:
            self.load_loans_tab()

    def load_period_data(self):
        if not self.current_period_id:
            return

        p_rows = DatabaseManager.execute_query("SELECT * FROM payroll_periods WHERE id = ?", (self.current_period_id,))
        if not p_rows:
            return
        p = p_rows[0]
        status = p.get("status") or "Draft"

        # Update badge
        if status == "Finalized":
            self.lbl_badge.setText("FINALIZED")
            self.lbl_badge.setStyleSheet("font-weight: 700; padding: 4px 12px; border-radius: 4px; background-color: #DCFCE7; color: #166534;")
            self.btn_calculate.setEnabled(False)
            self.btn_finalize.setEnabled(False)
            self.btn_reopen.setVisible(True)
        elif status == "Calculated":
            self.lbl_badge.setText("CALCULATED")
            self.lbl_badge.setStyleSheet("font-weight: 700; padding: 4px 12px; border-radius: 4px; background-color: #EFF6FF; color: #1D4ED8;")
            self.btn_calculate.setEnabled(True)
            self.btn_finalize.setEnabled(True)
            self.btn_reopen.setVisible(False)
        else:
            self.lbl_badge.setText("DRAFT (PREVIEW)")
            self.lbl_badge.setStyleSheet("font-weight: 700; padding: 4px 12px; border-radius: 4px; background-color: #FEF3C7; color: #92400E;")
            self.btn_calculate.setEnabled(True)
            self.btn_finalize.setEnabled(True)
            self.btn_reopen.setVisible(False)

        # Load payroll details
        entries = DatabaseManager.execute_query(
            """SELECT pd.*, e.employee_number, e.full_name,
                      pd.late_amount as late_deduction,
                      (pd.attendance_bonus + pd.other_bonuses) as total_bonuses,
                      pd.allowances as total_allowances,
                      pd.advance_deduction as salary_advance_deduction,
                      (pd.other_deductions + pd.no_pay_deduction) as manual_deduction,
                      pd.epf_employee as epf_employee_amount,
                      pd.apit_tax as apit_amount,
                      pd.epf_employer as epf_employer_amount,
                      pd.etf_employer as etf_employer_amount
               FROM payroll_details pd
               JOIN payroll_runs pr ON pd.run_id = pr.id
               JOIN employees e ON pd.employee_id = e.id
               WHERE pr.period_id = ?
               ORDER BY e.employee_number ASC""",
            (self.current_period_id,)
        )

        if not entries:
            # Display active staff in draft preview with estimated statutory figures
            draft_emps = DatabaseManager.execute_query(
                "SELECT id, employee_number, full_name, basic_salary FROM employees WHERE employment_status = 'Active' ORDER BY employee_number ASC"
            )
            self.table_calc.setRowCount(len(draft_emps))
            tot_draft_basic = Decimal("0.00")
            tot_draft_epf8 = Decimal("0.00")
            tot_draft_net = Decimal("0.00")
            tot_draft_epf12 = Decimal("0.00")
            tot_draft_etf3 = Decimal("0.00")
            tot_draft_cost = Decimal("0.00")

            for r_idx, r in enumerate(draft_emps):
                basic = Decimal(str(r["basic_salary"] or 0))
                epf8 = round_currency(basic * Decimal("0.08"))
                net = round_currency(basic - epf8)
                epf12 = round_currency(basic * Decimal("0.12"))
                etf3 = round_currency(basic * Decimal("0.03"))
                cost = round_currency(basic + epf12 + etf3)

                tot_draft_basic += basic
                tot_draft_epf8 += epf8
                tot_draft_net += net
                tot_draft_epf12 += epf12
                tot_draft_etf3 += etf3
                tot_draft_cost += cost

                cols = [
                    r["employee_number"], r["full_name"], format_currency(basic),
                    "0", "Rs. 0.00", "0.0", "Rs. 0.00", "Rs. 0.00", "Rs. 0.00",
                    "Rs. 0.00", "Rs. 0.00", "Rs. 0.00", format_currency(epf8), "Rs. 0.00",
                    format_currency(net), format_currency(epf12), format_currency(etf3)
                ]
                for c_idx, val in enumerate(cols):
                    item = QTableWidgetItem(val)
                    if c_idx in (0, 3, 5):
                        item.setTextAlignment(Qt.AlignCenter)
                    elif c_idx >= 2:
                        item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                    if c_idx == 14:
                        item.setForeground(Qt.darkGreen)
                    self.table_calc.setItem(r_idx, c_idx, item)

            self.lbl_tot_basic.setText(f"Basic: {format_currency(tot_draft_basic)}")
            self.lbl_tot_ot.setText("OT: Rs. 0.00")
            self.lbl_tot_ded.setText(f"Deductions (Est. EPF): {format_currency(tot_draft_epf8)}")
            self.lbl_tot_net.setText(f"Est. Net Salary: {format_currency(tot_draft_net)}")
            self.lbl_tot_epf8.setText(f"EPF 8%: {format_currency(tot_draft_epf8)}")
            self.lbl_tot_epf12.setText(f"EPF 12%: {format_currency(tot_draft_epf12)}")
            self.lbl_tot_etf3.setText(f"ETF 3%: {format_currency(tot_draft_etf3)}")
            self.lbl_tot_cost.setText(f"Est. Employer Cost: {format_currency(tot_draft_cost)}")
            return

        self.table_calc.setRowCount(len(entries))

        tot_basic = Decimal("0.00")
        tot_ot = Decimal("0.00")
        tot_ded = Decimal("0.00")
        tot_net = Decimal("0.00")
        tot_epf8 = Decimal("0.00")
        tot_epf12 = Decimal("0.00")
        tot_etf3 = Decimal("0.00")
        tot_cost = Decimal("0.00")

        for r_idx, r in enumerate(entries):
            basic = Decimal(str(r["basic_salary"]))
            late_min = r["late_minutes"] or 0
            late_ded = Decimal(str(r["late_deduction"]))
            ot_hrs = round(Decimal(str(r["ot_hours"])), 2)
            ot_amt = Decimal(str(r["ot_amount"]))
            bonuses = Decimal(str(r.get("total_bonuses") or 0))
            allowances = Decimal(str(r.get("total_allowances") or 0))
            advance = Decimal(str(r.get("salary_advance_deduction") or 0))
            loan = Decimal(str(r.get("loan_deduction") or 0))
            other_ded = Decimal(str(r.get("manual_deduction") or 0)) + Decimal(str(r.get("no_pay_deduction") or 0))
            epf8 = Decimal(str(r["epf_employee_amount"]))
            apit = Decimal(str(r["apit_amount"]))
            net = Decimal(str(r["net_salary"]))
            epf12 = Decimal(str(r["epf_employer_amount"]))
            etf3 = Decimal(str(r["etf_employer_amount"]))
            cost = Decimal(str(r["total_employer_cost"]))

            tot_basic += basic
            tot_ot += ot_amt
            tot_ded += Decimal(str(r["total_employee_deductions"]))
            tot_net += net
            tot_epf8 += epf8
            tot_epf12 += epf12
            tot_etf3 += etf3
            tot_cost += cost

            cols = [
                r["employee_number"],
                r["full_name"],
                format_currency(basic),
                str(late_min),
                format_currency(late_ded),
                str(ot_hrs),
                format_currency(ot_amt),
                format_currency(bonuses),
                format_currency(allowances),
                format_currency(advance),
                format_currency(loan),
                format_currency(other_ded),
                format_currency(epf8),
                format_currency(apit),
                format_currency(net),
                format_currency(epf12),
                format_currency(etf3)
            ]

            for c_idx, val in enumerate(cols):
                item = QTableWidgetItem(val)
                if c_idx in (0, 3, 5):
                    item.setTextAlignment(Qt.AlignCenter)
                elif c_idx >= 2:
                    item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                if c_idx == 14:  # Net Salary
                    item.setForeground(Qt.darkGreen)
                    item.setFont(self.font())
                self.table_calc.setItem(r_idx, c_idx, item)

        # Update totals row
        self.lbl_tot_basic.setText(f"Basic: {format_currency(tot_basic)}")
        self.lbl_tot_ot.setText(f"OT: {format_currency(tot_ot)}")
        self.lbl_tot_ded.setText(f"Deductions: {format_currency(tot_ded)}")
        self.lbl_tot_net.setText(f"Total Net Salary: {format_currency(tot_net)}")
        self.lbl_tot_epf8.setText(f"EPF 8%: {format_currency(tot_epf8)}")
        self.lbl_tot_epf12.setText(f"EPF 12%: {format_currency(tot_epf12)}")
        self.lbl_tot_etf3.setText(f"ETF 3%: {format_currency(tot_etf3)}")
        self.lbl_tot_cost.setText(f"Total Employer Cost: {format_currency(tot_cost)}")

    def load_bonuses_tab(self):
        sql = """
            SELECT eb.*, e.employee_number, e.full_name
            FROM employee_bonuses eb
            JOIN employees e ON eb.employee_id = e.id
            ORDER BY eb.id DESC
        """
        rows = DatabaseManager.execute_query(sql)
        self.table_bonuses.setRowCount(len(rows))

        for r_idx, r in enumerate(rows):
            e_str = f"{r['employee_number']} - {r['full_name']}"
            amt = Decimal(str(r["amount"]))
            self.table_bonuses.setItem(r_idx, 0, QTableWidgetItem(e_str))
            self.table_bonuses.setItem(r_idx, 1, QTableWidgetItem(r["category_name"]))
            
            it_amt = QTableWidgetItem(format_currency(amt))
            it_amt.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.table_bonuses.setItem(r_idx, 2, it_amt)

            self.table_bonuses.setItem(r_idx, 3, QTableWidgetItem(str(r.get("bonus_date") or "")))
            self.table_bonuses.setItem(r_idx, 4, QTableWidgetItem(str(r.get("description") or "")))

            btn_del = QPushButton("Delete")
            btn_del.setObjectName("DangerBtn")
            btn_del.setFixedHeight(26)
            eid = r["id"]
            btn_del.clicked.connect(lambda _, row_id=eid: self.delete_bonus_entry(row_id))
            self.table_bonuses.setCellWidget(r_idx, 5, btn_del)

    def delete_bonus_entry(self, entry_id: int):
        reply = QMessageBox.question(self, "Confirm Delete", "Delete this bonus/allowance entry?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            DatabaseManager.execute_update("DELETE FROM employee_bonuses WHERE id = ?", (entry_id,))
            self.load_bonuses_tab()

    def load_loans_tab(self):
        loans = LoanService.get_employee_loans(status="All")
        self.table_loans.setRowCount(len(loans))

        for r_idx, l in enumerate(loans):
            e_str = f"{l['employee_number']} - {l['full_name']}"
            orig = Decimal(str(l["original_amount"]))
            inst = Decimal(str(l["monthly_instalment"]))
            bal = Decimal(str(l["outstanding_balance"]))

            self.table_loans.setItem(r_idx, 0, QTableWidgetItem(e_str))
            self.table_loans.setItem(r_idx, 1, QTableWidgetItem(l["loan_type"]))
            
            it_orig = QTableWidgetItem(format_currency(orig))
            it_orig.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.table_loans.setItem(r_idx, 2, it_orig)

            it_inst = QTableWidgetItem(format_currency(inst))
            it_inst.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.table_loans.setItem(r_idx, 3, it_inst)

            it_bal = QTableWidgetItem(format_currency(bal))
            it_bal.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.table_loans.setItem(r_idx, 4, it_bal)

            self.table_loans.setItem(r_idx, 5, QTableWidgetItem(str(l.get("loan_date") or "")))
            
            st_item = QTableWidgetItem(l["status"])
            st_item.setTextAlignment(Qt.AlignCenter)
            if l["status"] == "Active":
                st_item.setForeground(Qt.darkGreen)
            else:
                st_item.setForeground(Qt.gray)
            self.table_loans.setItem(r_idx, 6, st_item)

            lid = l["id"]
            btn_del = QPushButton("Close / Settle")
            btn_del.setObjectName("SecondaryBtn")
            btn_del.setFixedHeight(26)
            btn_del.clicked.connect(lambda _, loan_id=lid: self.settle_loan(loan_id))
            self.table_loans.setCellWidget(r_idx, 7, btn_del)

    def settle_loan(self, loan_id: int):
        reply = QMessageBox.question(self, "Confirm Settle", "Mark this loan / advance as fully settled?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            DatabaseManager.execute_update(
                "UPDATE employee_loans SET outstanding_balance = 0, status = 'Settled', updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (loan_id,)
            )
            self.load_loans_tab()

    def calculate_payroll(self):
        if not self.current_period_id:
            QMessageBox.warning(self, "Select Period", "Please select or create a payroll period first.")
            return

        try:
            PayrollService.calculate_payroll_run(self.current_period_id)
            QMessageBox.information(self, "Calculation Complete", "Successfully calculated salary for all active employees!")
            self.load_period_data()
        except Exception as e:
            QMessageBox.critical(self, "Calculation Error", f"Failed to calculate payroll:\n{str(e)}")

    def finalize_payroll(self):
        if not self.current_period_id:
            return

        # Explicit required confirmation dialog
        reply = QMessageBox.question(
            self,
            "Confirm Finalization",
            "Are you sure you want to finalize payroll for this period?\nFinalized payroll cannot be changed.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        try:
            PayrollService.finalize_payroll(self.current_period_id)
            QMessageBox.information(
                self,
                "Payroll Finalized",
                "Payroll finalized successfully! Period is now locked, loan balances updated, and reports ready."
            )
            self.load_period_data()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to finalize payroll:\n{str(e)}")

    def reopen_payroll(self):
        if not self.current_period_id:
            return

        reply = QMessageBox.question(
            self,
            "Confirm Reopen",
            "Are you sure you want to reopen this finalized payroll period for recalculation?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            try:
                PayrollService.reopen_payroll_period(self.current_period_id)
                QMessageBox.information(self, "Period Reopened", "Payroll period successfully reopened. You can now modify data and recalculate salary.")
                self.load_period_data()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to reopen period:\n{str(e)}")

    def export_excel(self):
        if not self.current_period_id:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export Salary Sheet to Excel", "Monthly_Salary_Sheet.xlsx", "Excel Files (*.xlsx)")
        if not path:
            return

        try:
            ExcelReportService.export_monthly_salary_sheet(self.current_period_id, path)
            QMessageBox.information(self, "Exported", f"Salary sheet exported successfully to:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Export Error", f"Failed to export Excel:\n{str(e)}")
