# SRI LANKAN PAYROLL MANAGEMENT SYSTEM
## User Operating Manual & Staff Guide

---

### Introduction

The **Sri Lankan Payroll Management System** is a streamlined, professional offline Windows desktop application built specifically for institutions, schools, offices, and small-to-medium enterprises employing approximately 20–25 staff members.

The application requires **no internet connectivity** and stores all company records securely in a local SQLite database. The system is designed to be operated comfortably by ordinary office staff without complex IT training.

---

### The 6 Core System Modules

```
┌─────────────────────────────────────────────────────────────┐
│                 PAYROLL MANAGEMENT SYSTEM                   │
├──────────────┬──────────────────────────────────────────────┤
│ 1. Dashboard │ Executive overview, KPI cards & alerts       │
│ 2. Employees │ Employee registry, Add modal & 4-tab profile │
│ 3. Attendance│ Daily punch logs, fast fill & auto-OT/Late   │
│ 4. Salary    │ Unified 6-in-1 calculation, loans & bonuses  │
│ 5. Reports   │ 7-in-1 reports center, Excel & PDF exports   │
│ 6. Settings  │ Company profile, shift hours & backup tools  │
└──────────────┴──────────────────────────────────────────────┘
```

---

### Module 1: Dashboard

1. **Current Period:** Shows active payroll dates (e.g. `2026-05-01 to 2026-05-31`).
2. **4 KPI Summary Cards:**
   - **Total Employees:** Number of active employees currently on the institute register.
   - **Today's Present:** Number of employees marked Present or Late today.
   - **Month Basic Salary:** Sum of basic salaries across all active personnel.
   - **Estimated Net Salary:** Total net salary payable for the current period.
3. **Quick Actions:**
   - `[ + Add Employee ]`: Navigates to Employees and opens the registration modal.
   - `[ 📅 Mark Attendance ]`: Jumps directly to today's attendance table.
   - `[ 🧮 Calculate Salary ]`: Opens the Salary & Payroll calculation tab.
   - `[ 📊 Export Salary Sheet ]`: Opens the Reports center to export the salary sheet.
4. **Recent Activities:** Lists recently registered employees, recent attendance punch logs, and latest payroll calculations.

---

### Module 2: Employees Management

#### Viewing and Searching Employees
- Use the **Search box** at the top to filter by employee name, ID number, or NIC in real-time.
- Use the **Status dropdown** to view Active or Inactive employees.
- Click **[ View ]** on any employee row or double-click the row to view the 4-tab employee profile.

#### Adding a New Employee
1. Click **[ + ADD EMPLOYEE ]**.
2. Fill in the required fields:
   - **Employee ID** (e.g. `EMP-001`)
   - **Full Name**
   - **NIC Number**
   - **Contact Number**
   - **Basic Salary (LKR)**
   - **EPF Member Number** (e.g. `101`)
   - **Date Joined**
   - **Designation**
   - **Status** (Active / Inactive)
   - Optional: Residential Address, Bank Name, Account Number, Branch.
3. Click **[ Save Employee ]**. The employee is saved immediately with strict EPF uniqueness validation.

#### 4-Tab Employee Detail Viewer
- **Tab 1 (Personal Details):** Name, ID, NIC, Contact, Address, Joined Date, Designation, and Status.
- **Tab 2 (Salary Details):** Basic Salary, Bank Name, Account Number, Branch, and EPF Member Number.
- **Tab 3 (Attendance History):** Historical punch times, late minutes, and overtime minutes.
- **Tab 4 (Salary History):** Past salaries paid, with basic salary, OT, allowances, deductions, and net pay.

---

### Module 3: Streamlined Attendance

#### Daily Attendance Entry
1. Select the date using the calendar picker, or click **[ TODAY ]**, **[ ◀ PREVIOUS DAY ]**, or **[ NEXT DAY ▶ ]**.
2. The software automatically loads all active employees.
3. Type the **Actual IN** (e.g. `08:35`) and **Actual OUT** (e.g. `18:00`) times.
4. The system automatically computes:
   - **Late Minutes:** If IN time exceeds scheduled time plus the 5-minute grace period.
   - **OT Minutes:** If OUT time exceeds scheduled departure.
   - **Status Badge:** Updates color automatically (Green for Present, Orange for Late, Red for Absent).
5. Click **[ 💾 SAVE ATTENDANCE ]** to persist all records to the local database.

#### Fast Fill for Normal Days
- Click **[ ⚡ FAST FILL: ALL PRESENT ]** to automatically populate normal scheduled working hours (08:30 to 17:00) for all employees with zero late and zero OT. Click Save when done.

#### Monthly Attendance Summary
- Click **[ 📅 VIEW MONTHLY ATTENDANCE ]** to view a full monthly breakdown per employee showing total present days, absent days, late minutes, and OT hours.

---

### Module 4: All-in-One Salary & Payroll

#### The Unified Payroll Workflow
All salary calculations, bonuses, salary advances, loans, EPF/ETF contributions, and payroll finalization are handled in this single section:

1. **Select Period:** Choose a period from the dropdown or click **[ + Custom Period ]** to create a non-standard date range (e.g. `10 May – 10 June`).
2. **Tab 2 (Bonuses & Allowances):**
   - Click **[ + Add Bonus / Allowance ]** to record festival bonuses, attendance allowances, or performance bonuses for any employee.
3. **Tab 3 (Advances & Loans):**
   - Click **[ + Issue Advance / Loan ]** to record salary advances (deducted in full in the current period) or multi-instalment loans (automatically deducted monthly).
4. **Tab 1 (Calculation & Summary):**
   - Click **[ 🧮 CALCULATE SALARY ]**.
   - The preview table immediately populates all 17 columns:
     - Employee ID, Name, Basic Salary, Late Minutes, Late Deduction, OT Hours, OT Amount, Bonuses, Allowances, Advances, Loans, Other Deductions, EPF Employee (8%), APIT Tax, Net Salary, EPF Employer (12%), ETF Employer (3%).
   - Review the bottom totals bar:
     - Total Basic Salary, Total OT, Total Deductions, Total Net Salary, Total EPF 8%, Total EPF 12%, Total ETF 3%, Total Employer Cost.
5. **Finalize Payroll:**
   - Click **[ 🔒 FINALIZE PAYROLL ]**.
   - Confirm the prompt: *"Are you sure you want to finalize payroll for this period? Finalized payroll cannot be changed."*
   - Once finalized, the period is locked, loan balances are updated, and reports are ready.

---

### Module 5: Simple & Practical Reports

Select the payroll period and choose from 7 clear report options:

1. **Final Monthly Salary Excel:** Complete institutional salary sheet with all calculated columns, formula sums, and signature blocks (*Prepared By*, *Checked By*, *Approved By*).
2. **Attendance Report:** Total present days, absent days, late minutes, and OT hours.
3. **Individual Employee Salary History:** Complete historical record of earnings and deductions.
4. **Overtime Report:** OT hours, hourly rates, and total OT amounts.
5. **Late Deduction Report:** Late minutes and total late deductions.
6. **EPF / ETF Summary:** EPF 8%, EPF 12%, and ETF 3% statutory contributions return.
7. **Individual Payslip PDF:** Printable bilingual PDF payslip with company branding and signature lines.

- Click **[ 📊 EXPORT EXCEL ]** to save to Excel.
- Click **[ 📄 EXPORT PDF / PRINT ]** to generate PDF payslips.
- Click **[ 📁 Open Folder ]** to open the exports directory in Windows Explorer.

---

### Module 6: Grouped Settings

Organized into 4 clean groups:
- **Group A (Company Information):** Set company name, address, phone, email, logo path, and EPF/ETF employer registration numbers.
- **Group B (Working Time):** Default shift start (08:30), shift end (17:00), 25-day divisor, OT multiplier (1.5x), late deduction multiplier (1.0x), and grace period (5 mins).
- **Group C (Statutory Rates):** Statutory contribution percentages (EPF Emp 8%, EPF Empr 12%, ETF Empr 3%) and APIT tax brackets.
- **Group D (Database Management):**
  - **[ 💾 BACKUP DATABASE NOW ]**: Creates a timestamped compressed backup snapshot in ZIP format.
  - **[ 🔄 RESTORE DATABASE ]**: Safely restore database from any previous backup archive.
  - **[ 📁 OPEN BACKUP FOLDER ]**: Opens the backup storage folder.
  - View the exact date, time, and file size of the latest backup.
