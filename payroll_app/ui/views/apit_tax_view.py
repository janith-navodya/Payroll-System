"""
APIT Tax Management View.
Sri Lanka Inland Revenue Department progressive personal income tax tables,
bracket viewer, personal tax relief, and interactive income tax calculator.
"""

from decimal import Decimal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QDoubleSpinBox, QFrame, QFormLayout, QComboBox
)
from PySide6.QtCore import Qt
from ...core.config import format_currency
from ...database.connection import DatabaseManager
from ...engines.apit_engine import ApitEngine


class ApitTaxView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.apit_engine = ApitEngine()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        # Header Title
        h_bar = QHBoxLayout()
        v_title = QVBoxLayout()
        lbl_title = QLabel("APIT Tax Management")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: 700; color: #1B365D;")
        lbl_sub = QLabel("Inland Revenue Department (IRD) progressive income tax brackets, reliefs, and tax simulation")
        lbl_sub.setStyleSheet("font-size: 12px; color: #64748B;")
        v_title.addWidget(lbl_title)
        v_title.addWidget(lbl_sub)
        h_bar.addLayout(v_title)
        h_bar.addStretch()

        layout.addLayout(h_bar)

        # Slabs Table
        lbl_tbl = QLabel("Standard Monthly APIT Tax Slabs (Primary Employment)")
        lbl_tbl.setStyleSheet("font-size: 14px; font-weight: 700; color: #1B365D;")
        layout.addWidget(lbl_tbl)

        self.table_slabs = QTableWidget()
        self.table_slabs.setColumnCount(4)
        self.table_slabs.setHorizontalHeaderLabels([
            "Slab Order", "Bracket Description", "Monthly Limit (LKR)", "Tax Rate (%)"
        ])
        self.table_slabs.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        for col in [0, 2, 3]:
            self.table_slabs.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeToContents)
        self.table_slabs.setMaximumHeight(230)
        layout.addWidget(self.table_slabs)

        # Interactive Calculator Frame
        calc_box = QFrame()
        calc_box.setObjectName("CardWidget")
        v_c = QVBoxLayout(calc_box)
        lbl_c_title = QLabel("Interactive APIT Tax Calculator")
        lbl_c_title.setStyleSheet("font-size: 14px; font-weight: 700; color: #1B365D;")
        v_c.addWidget(lbl_c_title)

        f = QFormLayout()
        self.spn_test_gross = QDoubleSpinBox()
        self.spn_test_gross.setMaximum(99999999.00)
        self.spn_test_gross.setValue(250000.00)
        self.spn_test_gross.setPrefix("Rs. ")
        self.spn_test_gross.valueChanged.connect(self.calculate_test_tax)

        self.cmb_test_type = QComboBox()
        self.cmb_test_type.addItem("Primary Employment (With Standard Relief)", False)
        self.cmb_test_type.addItem("Secondary Employment (Flat 20%)", True)
        self.cmb_test_type.currentIndexChanged.connect(self.calculate_test_tax)

        self.lbl_calc_tax = QLabel("Rs. 0.00")
        self.lbl_calc_tax.setStyleSheet("font-size: 16px; font-weight: 700; color: #EF4444;")

        self.lbl_effective_rate = QLabel("0.0%")
        self.lbl_effective_rate.setStyleSheet("font-size: 13px; font-weight: 600; color: #1B365D;")

        f.addRow("Monthly Gross Taxable Earnings:", self.spn_test_gross)
        f.addRow("Employment Declaration:", self.cmb_test_type)
        f.addRow("Calculated Monthly APIT Tax:", self.lbl_calc_tax)
        f.addRow("Effective Tax Rate:", self.lbl_effective_rate)
        v_c.addLayout(f)
        layout.addWidget(calc_box)

        layout.addStretch()
        self.load_slabs()
        self.calculate_test_tax()

    def load_slabs(self):
        brackets = DatabaseManager.execute_query(
            """
            SELECT * FROM apit_tax_brackets ORDER BY bracket_order ASC
            """
        )
        self.table_slabs.setRowCount(0)
        for b in brackets:
            row = self.table_slabs.rowCount()
            self.table_slabs.insertRow(row)

            self.table_slabs.setItem(row, 0, QTableWidgetItem(str(b["bracket_order"])))
            self.table_slabs.setItem(row, 1, QTableWidgetItem(b["slab_name"]))
            limit_str = format_currency(b["monthly_limit"]) if b["monthly_limit"] < 900000000 else "Balance Exceeding Slabs"
            self.table_slabs.setItem(row, 2, QTableWidgetItem(limit_str))
            self.table_slabs.setItem(row, 3, QTableWidgetItem(f"{b['tax_rate']*100:.1f}%"))

    def calculate_test_tax(self):
        gross = Decimal(str(self.spn_test_gross.value()))
        is_secondary = self.cmb_test_type.currentData()
        res = self.apit_engine.calculate_monthly_tax(gross, is_secondary_employment=is_secondary)
        self.lbl_calc_tax.setText(format_currency(res["apit_tax"]))
        self.lbl_effective_rate.setText(f"{res['effective_rate']:.2f}%")
