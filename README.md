# Professional Sri Lankan Payroll & Attendance Management System (V1.0)

A modern, high-performance, and reliable Windows Desktop Payroll Management System tailored for institutions and businesses with 20–25 employees. Built with native C# .NET WPF for the frontend and a decoupled Python backend for exact financial and attendance calculations, backed by SQLite.

---

## 1. System Architecture

The application adopts a clean, decoupled architecture:

```
+--------------------------------------------------------------+
|                    C# .NET WPF Frontend                      |
| (Native Windows desktop UI, responsive layout, full-screen)  |
+------------------------------+-------------------------------+
                               |  Local JSON REST API (Loopback)
                               v
+--------------------------------------------------------------+
|                     Python 3.x Backend                       |
|   (Financial Decimal precision, Statutory EPF/ETF engines,   |
|     attendance timings, Excel/PDF reporting, auto-backup)    |
+------------------------------+-------------------------------+
                               |  WAL mode, transactions, safety
                               v
+--------------------------------------------------------------+
|                     SQLite Local Database                    |
|      (Stored locally in %APPDATA%\SriLankanPayroll\data)      |
+--------------------------------------------------------------+
```

### Technology Stack
- **Frontend**: C# with .NET Windows Presentation Foundation (WPF).
  - Modern, responsive desktop components using Grid, StackPanel, and DataGrid layouts.
  - Full-screen by default (`WindowState="Maximized"`).
  - Clean styling with modern enterprise palette: Primary `#2563EB`, Sidebar `#172554`, Background `#F5F7FB`.
  - Zero browser dependencies and zero Tkinter/PyQt layout glitches.
- **Backend**: Python 3.13.
  - Decimal-based arithmetic (`ROUND_HALF_UP`) for financial precision.
  - Decoupled calculations: changing UI colors, buttons, or screens never affects calculations.
  - Local HTTP REST server on loopback (`http://127.0.0.1:54321`) without requiring an internet connection.
- **Database**: SQLite 3.
  - Stored safely in local `%APPDATA%\SriLankanPayroll\data\payroll.db`.
  - Automatic pre-migration and pre-restore snapshots.
  - Preserves employee history and historical payroll snapshots.

---

## 2. Core Modules

The application navigation is streamlined to **ONLY** 6 sections:

1. **Dashboard**:
   - Total active registered employees.
   - Real-time today's attendance count.
   - Current active/draft payroll period with status indicator.
   - Last finalized payroll total net payout summary.
   - 4 Quick-Action buttons: *Add Employee*, *Enter Attendance*, *Process Payroll*, *View Reports*.

2. **Employees**:
   - Search by name, employee number, or NIC number.
   - Filter by status (*Active* / *Inactive*).
   - Add and edit employee details (ID, Full Name, NIC, Contact, Address, Designation, Joining Date, Basic Salary, Bank details).
   - Deactivate employees safely without deleting historical payroll or attendance records.
   - Employee History viewer showing past 30 days attendance and historical payslips.

3. **Attendance**:
   - Single-screen daily attendance table for all active employees.
   - Date picker to view or enter past/present attendance.
   - Manual entry of *In Time* and *Out Time* (supports 24-hr `HH:MM` and 12-hr AM/PM).
   - Auto-calculation of:
     - **Late Minutes**: Arriving after standard start time (Default: 8:00 AM).
     - **Working Hours**: Total hours worked.
     - **Overtime Hours**: Working beyond scheduled end time (Default: 5:00 PM).
   - "Fill All On-Time (08:00 - 17:00)" quick-action button for rapid data entry.
   - Direct batch save with database transaction safety.

4. **Payroll Processing**:
   - **Flexible Payroll Periods**: Custom date ranges (e.g., `2026-05-10` to `2026-06-10`).
   - **Configurable Working Days Divisor**: 25, 26, or any authorized user-entered divisor.
   - Complete 20-column salary sheet table with horizontal scroll and totals row:
     - Basic Salary, OT Hours, OT Amount, Late Minutes, Late Deduction.
     - Attendance Bonus, Other Bonuses, Allowances, Gross Earnings.
     - Advance Deductions, Loan Installments, Other Deductions, Employee EPF (8%).
     - Total Deductions, Net Salary.
     - Employer EPF (12%), Employer ETF (3%), Total Contributions.
   - Detailed calculation breakdown dialog for each employee showing exact rate formulas.
   - Loan remaining balance reduction upon approval.
   - Freeze and lock snapshots upon approval.
   - Professional Excel export matching approved payroll.

5. **Reports**:
   - Payroll Summary Statement.
   - EPF/ETF Statutory Remittance Summary.
   - Attendance Summary (Present days, total hours, late minutes, OT hours).
   - Late Attendance Report & Overtime Report.
   - Advances & Loans Report (with remaining balances).
   - Bonuses & Allowances Report.
   - Individual Employee PDF Payslip generation (using ReportLab).
   - Excel export for all report types.

6. **Settings**:
   - **Company Settings**: Institution Name, Registration Number, Address, Contact, EPF Employer Number, Currency.
   - **Working Time Settings**: Standard Shift Start (`08:00`), Shift End (`17:00`), Shift Hours (`8.0`), Overtime Multiplier (`1.5`).
   - **Statutory EPF & ETF Settings**:
     - Standard Sri Lankan statutory mode (Employee EPF 8%, Employer EPF 12%, Employer ETF 3%). Employer contributions are never deducted from employee net salary.
     - Custom arrangement mode (custom percentages clearly labeled as custom).
   - **Database & Backup**:
     - Backup Database Now (creates timestamped snapshot in `backups/`).
     - Restore from Backup (automatically creates pre-restore safety copy first).
     - Live list of backups with file sizes and timestamps.

---

## 3. Mathematical & Statutory Calculation Formulas

Let:
$$\text{Basic Salary} = \text{Monthly Basic Salary}$$
$$\text{Working Days} = \text{Configured Working Days Divisor (e.g. 25)}$$
$$\text{Shift Hours} = 8.0 \text{ hours}$$

1. **Salary per Day**:
   $$\text{Daily Rate} = \frac{\text{Basic Salary}}{\text{Working Days}}$$

2. **Salary per Hour**:
   $$\text{Hourly Rate} = \frac{\text{Daily Rate}}{\text{Shift Hours}}$$

3. **Salary per Minute**:
   $$\text{Minute Rate} = \frac{\text{Hourly Rate}}{60}$$

4. **Late Deduction**:
   $$\text{Late Deduction} = \text{Total Late Minutes} \times \text{Minute Rate}$$

5. **Overtime Payment**:
   $$\text{OT Rate} = \text{Hourly Rate} \times \text{OT Multiplier (1.5)}$$
   $$\text{OT Payment} = \text{Total OT Hours} \times \text{OT Rate}$$

6. **Statutory Contributions (Sri Lanka)**:
   - $\text{Employee EPF (8\%)} = \text{EPF Base} \times 0.08$ (Deducted from Employee)
   - $\text{Employer EPF (12\%)} = \text{EPF Base} \times 0.12$ (Paid by Employer, NOT deducted from Employee)
   - $\text{Employer ETF (3\%)} = \text{ETF Base} \times 0.03$ (Paid by Employer, NOT deducted from Employee)
   - $\text{Total Contributions} = \text{Employee EPF} + \text{Employer EPF} + \text{Employer ETF}$

7. **Net Payable Salary**:
   $$\text{Gross Earnings} = \text{Basic Salary} + \text{OT Amount} + \text{Bonuses} + \text{Allowances}$$
   $$\text{Total Deductions} = \text{Late Deduction} + \text{Advance} + \text{Loan Installment} + \text{Other Deductions} + \text{Employee EPF}$$
   $$\text{Net Salary} = \text{Gross Earnings} - \text{Total Deductions}$$

---

## 4. Automated Test Verification

Automated test suite (`V0.1/backend/tests/run_all_tests.py`) runs 15 comprehensive tests covering all required formulas and workflows:

```
test_01_salary_per_day .................................................... ok
test_02_salary_per_hour ................................................... ok
test_03_salary_per_minute ................................................. ok
test_04_late_deduction .................................................... ok
test_05_overtime_calculation .............................................. ok
test_06_advance_deductions ................................................ ok
test_07_loan_installment_calculations ..................................... ok
test_08_bonus_calculations ................................................ ok
test_09_allowance_calculations ............................................ ok
test_10_epf_calculations .................................................. ok
test_11_etf_calculations .................................................. ok
test_12_net_salary_calculation ............................................ ok
test_13_payroll_period_date_filtering ..................................... ok
test_14_excel_export_totals ............................................... ok
test_15_complete_application_workflow ..................................... ok

----------------------------------------------------------------------
Ran 15 tests in 2.139s
OK (All passed)
```

To run the tests:
```powershell
python "V0.1/backend/tests/run_all_tests.py"
```

---

## 5. Running the Application

### Option A: Direct Windows Desktop Launch
Run `V0.1/dist/PayrollSystem/PayrollManagement.exe` or double-click `LaunchPayrollSystem.vbs`.

The application automatically:
1. Verifies the local Python calculation server.
2. Launches `backend/server.py` on loopback `127.0.0.1:54321`.
3. Opens the maximized native WPF desktop window.
4. Safely closes the backend process when the application exits.

### Option B: Building from Source
Using MSBuild:
```powershell
& "C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\MSBuild\Current\Bin\MSBuild.exe" "V0.1\frontend\PayrollManagement.csproj" /p:Configuration=Release
```

---

## 6. Safe Database Location & Backups

- **Live Database**: `%APPDATA%\SriLankanPayroll\data\payroll.db`
- **Automatic Backups**: `%APPDATA%\SriLankanPayroll\backups\payroll_backup_<timestamp>.db`
- **Safety Pre-Restore Guarantee**: Restoring any backup creates a safety copy of the current database before replacement.
