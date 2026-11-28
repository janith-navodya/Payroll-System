"""
Salary Structures & Components View.
Configure allowances and earnings components with individual statutory mappings:
- EPF applicability
- ETF applicability
- APIT taxability
- Inclusion in Gross Earnings
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QMessageBox, QDialog, QFormLayout,
    QLineEdit, QComboBox, QCheckBox
)
from PySide6.QtCore import Qt
from ...database.connection import DatabaseManager


class SalaryStructuresView(QWidget):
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
        lbl_title = QLabel("Salary Structures & Components")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: 700; color: #1B365D;")
        lbl_sub = QLabel("Configurable earnings, allowances, and statutory EPF/ETF contribution mappings")
        lbl_sub.setStyleSheet("font-size: 12px; color: #64748B;")
        v_title.addWidget(lbl_title)
        v_title.addWidget(lbl_sub)
        h_bar.addLayout(v_title)
        h_bar.addStretch()

        btn_add = QPushButton("+ Add Salary Component")
        btn_add.clicked.connect(self.add_component)
        h_bar.addWidget(btn_add)

        layout.addLayout(h_bar)

        # Components Table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "ID", "Component Name", "Type", "EPF Applicable",
            "ETF Applicable", "Taxable (APIT)", "Included in Gross"
        ])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        for col in [0, 2, 3, 4, 5, 6]:
            self.table.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeToContents)
        layout.addWidget(self.table)

        self.load_components()

    def load_components(self):
        comps = DatabaseManager.execute_query("SELECT * FROM salary_components ORDER BY id ASC")
        self.table.setRowCount(0)
        for c in comps:
            row = self.table.rowCount()
            self.table.insertRow(row)

            self.table.setItem(row, 0, QTableWidgetItem(str(c["id"])))
            self.table.setItem(row, 1, QTableWidgetItem(c["name"]))
            self.table.setItem(row, 2, QTableWidgetItem(c["component_type"]))

            lbl_epf = QLabel("YES" if c["is_epf_applicable"] else "NO")
            lbl_epf.setAlignment(Qt.AlignCenter)
            lbl_epf.setObjectName("BadgeSuccess" if c["is_epf_applicable"] else "BadgeWarning")
            self.table.setCellWidget(row, 3, lbl_epf)

            lbl_etf = QLabel("YES" if c["is_etf_applicable"] else "NO")
            lbl_etf.setAlignment(Qt.AlignCenter)
            lbl_etf.setObjectName("BadgeSuccess" if c["is_etf_applicable"] else "BadgeWarning")
            self.table.setCellWidget(row, 4, lbl_etf)

            lbl_tax = QLabel("YES" if c["is_taxable"] else "NO")
            lbl_tax.setAlignment(Qt.AlignCenter)
            lbl_tax.setObjectName("BadgeSuccess" if c["is_taxable"] else "BadgeWarning")
            self.table.setCellWidget(row, 5, lbl_tax)

            lbl_gross = QLabel("YES" if c["is_gross_applicable"] else "NO")
            lbl_gross.setAlignment(Qt.AlignCenter)
            lbl_gross.setObjectName("BadgeSuccess" if c["is_gross_applicable"] else "BadgeWarning")
            self.table.setCellWidget(row, 6, lbl_gross)

    def add_component(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("Add Salary Component")
        dlg.resize(400, 300)
        v = QVBoxLayout(dlg)
        f = QFormLayout()

        txt_name = QLineEdit()
        cmb_type = QComboBox()
        cmb_type.addItems(["Allowance", "Earning", "Bonus", "Incentive"])

        chk_epf = QCheckBox("EPF Applicable (Include in EPF Base)")
        chk_etf = QCheckBox("ETF Applicable (Include in ETF Base)")
        chk_tax = QCheckBox("Taxable (Include in APIT Base)")
        chk_gross = QCheckBox("Include in Gross Earnings")
        chk_gross.setChecked(True)

        f.addRow("Component Name *:", txt_name)
        f.addRow("Type:", cmb_type)
        f.addRow("", chk_epf)
        f.addRow("", chk_etf)
        f.addRow("", chk_tax)
        f.addRow("", chk_gross)
        v.addLayout(f)

        h = QHBoxLayout()
        h.addStretch()
        btn_cancel = QPushButton("Cancel")
        btn_cancel.setObjectName("SecondaryBtn")
        btn_cancel.clicked.connect(dlg.reject)
        btn_save = QPushButton("Save Component")

        def save():
            name = txt_name.text().strip()
            if not name:
                return
            sql = """
                INSERT INTO salary_components (name, component_type, is_epf_applicable, is_etf_applicable, is_taxable, is_gross_applicable)
                VALUES (?, ?, ?, ?, ?, ?)
            """
            DatabaseManager.execute_insert(sql, (
                name, cmb_type.currentText(),
                1 if chk_epf.isChecked() else 0,
                1 if chk_etf.isChecked() else 0,
                1 if chk_tax.isChecked() else 0,
                1 if chk_gross.isChecked() else 0
            ))
            dlg.accept()

        btn_save.clicked.connect(save)
        h.addWidget(btn_cancel)
        h.addWidget(btn_save)
        v.addLayout(h)

        if dlg.exec() == QDialog.Accepted:
            self.load_components()
