# SRI LANKAN PAYROLL MANAGEMENT SYSTEM
### Professional Offline Windows Desktop Application

A streamlined, modern, and reliable offline Windows desktop application tailored specifically for Sri Lankan institutes, offices, and small-to-medium businesses managing approximately 20–25 employees.

Designed for ordinary office staff with a simple, beautiful, and intuitive interface that eliminates unnecessary complexity while maintaining 100% adherence to Sri Lankan statutory rules (EPF 8%/12%, ETF 3%, APIT Inland Revenue tax brackets, and the Payment of Gratuity Act).

---

## Key Highlights

- **Tailored for 20–25 Employees:** Clear, clean workflows designed for non-technical office staff.
- **6 Clean Main Sections:**
  1. **Dashboard:** 4 essential summary cards, quick action shortcuts, and recent operational activity logs.
  2. **Employees:** Clean employee list with instant search, quick Add Employee modal, and a comprehensive 4-tab employee detail viewer.
  3. **Attendance:** Daily IN/OUT punch logging with automated late and overtime calculation, color-coded status badges, and monthly attendance summaries.
  4. **Salary & Payroll:** Unified 6-in-1 calculation console with integrated bonuses, allowances, salary advances, loan deductions, EPF/ETF contributions, live totals bar, and immutable finalization.
  5. **Reports:** Single-page reporting hub offering 7 clear report options, instant on-screen previews, and one-click Excel and PDF exports.
  6. **Settings:** Grouped into 4 clean categories: Company Information, Working Time Defaults, Statutory Rates, and Offline Database Management.
- **100% Offline Durability:** Runs locally on Windows 10 & 11 without requiring internet connectivity, web servers, or cloud dependencies.
- **Sri Lankan Statutory Precision:**
  - EPF Employee (8%) & EPF Employer (12%)
  - ETF Employer (3%, with 0% employee deduction)
  - APIT tax calculations per progressive Inland Revenue Department brackets
  - 25-day divisor daily and hourly wage calculations with exact Decimal arithmetic
- **Windows Executable:** Distributed as a standalone desktop application (`PayrollManagement.exe`) requiring no Python setup for end-users.

---

## 6 Main Sections Overview

### 1. Dashboard
- **Current Period Banner:** Displays active payroll cycle dates clearly.
- **4 Summary KPI Cards:**
  - Total Active Employees
  - Today's Present Employees
  - Current Month Basic Salary Total
  - Estimated Net Salary Payable
- **Quick Actions:** Single-click buttons to Add Employee, Mark Attendance, Calculate Salary, and Export Salary Sheet.
- **Recent Activities:** Tracks latest additions, attendance updates, and payroll runs.

### 2. Employees
- Clean table displaying: Employee ID, Full Name, Basic Salary, EPF Number, Contact Number, Status (Active/Inactive), and Actions (View / Edit / Deactivate).
- Real-time search filter by Name, Employee ID, or NIC.
- Simple **[ + ADD EMPLOYEE ]** modal dialog covering essential fields with EPF uniqueness protection.
- 4-tab Employee Profile dialog:
  1. *Personal Details* (Name, ID, NIC, Contact, Address, Joined Date, Designation, Status)
  2. *Salary Details* (Basic Salary, Bank Name, Account Number, Branch, EPF Member Number)
  3. *Attendance History* (Monthly punch logs and late/OT summary)
  4. *Salary History* (Past salaries received with net pay breakdown)

### 3. Attendance
- Calendar date picker with **[ TODAY ]**, **[ ◀ PREVIOUS DAY ]**, and **[ NEXT DAY ▶ ]** navigation.
- Single editable table showing: Employee, Scheduled IN, Actual IN, Scheduled OUT, Actual OUT, Late (Min), OT (Min), and Status.
- Visual status indicators: Present (Green), Late (Orange), Absent (Red), Leave (Blue), Holiday (Grey).
- Real-time auto-calculation of Late Minutes and OT Minutes upon entering actual punch times.
- **[ ⚡ FAST FILL: ALL PRESENT ]** button to quickly log standard working hours for ordinary days.
- Full Monday-to-Sunday support without forced Sunday offs.
- **[ 📅 VIEW MONTHLY ATTENDANCE ]** dialog displaying total days present, absent, late, and OT hours for the month.

### 4. Salary & Payroll
- All-in-one console combining salary calculation, bonuses, allowances, salary advances, loans, EPF, ETF, and finalization.
- Support for calendar months and flexible custom dates (e.g. 10 May – 10 June).
- Sub-tabs:
  1. *Payroll Calculation & Summary:* 17-column comprehensive salary breakdown with live sticky totals bar.
  2. *Bonuses & Allowances:* Quick entry and management of festival bonuses, attendance allowances, and special allowances.
  3. *Advances & Loans:* Salary advance issuance and multi-instalment loan tracking with balance settlements.
- **[ 🧮 CALCULATE SALARY ]**, **[ 🔒 FINALIZE PAYROLL ]** (with confirmation dialog and period lock), and **[ 📊 EXPORT EXCEL ]**.

### 5. Reports
- Clean 7-option reporting center:
  1. **Final Monthly Salary Excel:** Complete institution salary sheet with Basic, OT, Allowances, Deductions, EPF, ETF, Net Salary, formula totals, and signature blocks.
  2. **Attendance Report:** Monthly summary of present days, absent days, late minutes, and OT hours.
  3. **Individual Employee Salary History:** Historical salary records for selected or all employees.
  4. **Overtime Report:** Overtime hours, hourly rates, and total OT amounts.
  5. **Late Deduction Report:** Late minutes, deduction rates, and total deductions.
  6. **EPF / ETF Summary:** Statutory contributions schedule with member numbers ready for C-Form and ETF remittance.
  7. **Individual Payslip PDF:** Professional printable PDF payslips with bilingual headers and signature lines.
- Instant on-screen report preview and one-click **[ 📊 EXPORT EXCEL ]** and **[ 📄 EXPORT PDF / PRINT ]** buttons.

### 6. Settings
- Exactly 4 clean configuration groups:
  - **Group A (Company Information):** Name, Address, Phone, Email, Logo, EPF Employer Number, ETF Remittance Reference.
  - **Group B (Working Time):** Shift Start/End times, Working Hours per day, 25-day divisor, OT multiplier (1.5x), Late deduction multiplier (1.0x), Grace period (5 mins).
  - **Group C (Statutory Rates):** EPF Employee 8%, EPF Employer 12%, ETF Employer 3%, APIT tax brackets and exemption threshold.
  - **Group D (Database Management):** Manual Backup Database Now, Restore Database, Open Backup Folder, and Last Backup Date/Time tracking.

---

## Running the Application

### Running Standalone Executable (Windows)
1. Go to `dist/PayrollManagement/`.
2. Double-click `PayrollManagement.exe`.
3. The software opens in maximized window mode.

### Running from Python Source
```powershell
pip install -r requirements.txt
python -m payroll_app.main
```

### Running Automated Tests
```powershell
python -m unittest discover -s payroll_app/tests -t .
```

---

## License & Compliance
Built in compliance with the Shop and Office Employees Act, Wages Boards Ordinance, EPF Act No. 15 of 1958, ETF Act No. 46 of 1980, and Inland Revenue Department (IRD) APIT regulations of Sri Lanka.
