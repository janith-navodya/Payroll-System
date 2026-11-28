# SRI LANKAN PAYROLL, HR & EMPLOYEE MANAGEMENT SYSTEM
## Comprehensive User Operating Manual

---

### Introduction

Welcome to the **Sri Lankan Payroll, HR & Employee Management System**, a professional, fully offline desktop software tailored specifically for private and public sector companies, factories, institutes, and organizations operating in Sri Lanka.

The application operates without internet connectivity, storing all business records locally in an ACID-compliant, encrypted SQLite database. It fully conforms to Sri Lankan Labour Laws, the Employees' Provident Fund (EPF) Act, the Employees' Trust Fund (ETF) Board guidelines, the Payment of Gratuity Act No. 12 of 1983, and Inland Revenue Department (IRD) APIT tax tables.

---

### Module Guide

#### 1. Executive Dashboard
- **Key Performance Indicators:** Instant overview of Total Employees, Active Workforce, Inactive Employees, Current Payroll Period, Total Basic Salaries, Overtime, Late Deductions, Bonuses, Net Payable, and Total Company Costs.
- **Operational Alerts:** Proactive warnings for employees missing EPF numbers, missing attendance records, pending leave applications, unapproved payroll runs, and active loan balances.
- **Service Milestones:** Identifies employees reaching the statutory 5-year service milestone for gratuity eligibility.

#### 2. Employee Management
- **Complete Lifecycle:** Onboarding, probation tracking, confirmation, suspension, resignation, and retirement.
- **Registration Details:** 4-tab structured interface capturing Personal, Employment, Statutory (EPF/ETF/APIT), and Bank Salary Details.
- **EPF Protection:** Strict validation prevents assigning an EPF member number to multiple individuals, preserving statutory historical integrity.
- **Bulk CSV / Excel Export:** One-click export for management records.

#### 3. Attendance Management
- **Daily Punch Tracking:** Manual entry of Actual IN and Actual OUT times.
- **Automated Timings:** Calculates working hours, late minutes (exceeding grace periods), early departures, and overtime.
- **Bulk Attendance Entry:** Quickly mark entire departments or shifts Present or on Holiday/Poya Day.
- **Missing Attendance Audit:** Audits and lists employees who have not logged attendance for any scheduled workday.

#### 4. Shift & Roster Management
- **Custom Shifts:** Standard Day Shift (08:00–17:00), Morning, Evening, and Night Shift.
- **Overnight Shifts:** Handles shifts crossing midnight into the next calendar day.
- **Configurable Parameters:** Shift grace periods, unpaid break durations, paid hours, and overtime multipliers.

#### 5. Leave Management
- **Statutory Categories:** Annual Leave (14 days), Casual Leave (7 days), Medical Leave (14 days), Maternity Leave (84 days), and No Pay Leave.
- **Balance Tracking:** Auto-tracks entitled days, taken days, and remaining balances per calendar year.
- **Approval Workflow:** HR managers can review, approve, or reject applications with audit notes.

#### 6. Payroll Periods Management
- **Flexible Custom Periods:** Supports any payroll cycle (e.g., 10th of May to 10th of June, 21st to 20th, etc.).
- **Proration Models:** Fixed divisor (25 days), actual calendar days, or actual working days.
- **Period Locking:** Prevents accidental modification or recalculation of finalized periods.

#### 7. Salary Structures & Components
- **Configurable Earnings:** Basic Salary, Cost of Living Allowance (COLA), Attendance Allowance, Transport Allowance, Meal Allowance, Performance Incentives.
- **Statutory Contribution Bases:** Separately toggle EPF Applicability, ETF Applicability, and Taxability per component.

#### 8. Deductions Management
- **Deduction Categories:** Salary advances, loans, no-pay deductions, welfare society, and union dues.
- **Audit-Linked Deductions:** Records reason, reference number, and date for each deduction.

#### 9. Loans & Advances
- **Facility Issuance:** Record loan amount, disbursement date, monthly instalment, and number of instalments.
- **Automatic Deductions:** Payroll runs automatically deduct monthly instalments until the balance reaches zero.
- **Balance Protection:** Deductions are automatically capped at the remaining balance to prevent over-deductions.

#### 10. Bonuses & Allowances
- **One-Time & Recurring Payments:** Attendance bonus, yearly festival bonus, performance rewards.
- **Statutory Mapping:** Specific EPF/ETF applicability flags per bonus category.

#### 11. EPF & ETF Statutory Management
- **Standard Rates:**
  - **EPF Employee Contribution:** 8% (Deducted from employee net salary).
  - **EPF Employer Contribution:** 12% (Paid by company).
  - **Total EPF Contribution:** 20% (Combined).
  - **ETF Employer Contribution:** 3% (Paid by company; **0% employee deduction**).
- **Statutory Splitting:** Splits custom payroll periods into respective calendar contribution months for central bank submissions.

#### 12. APIT Tax Management
- **Inland Revenue Department Progressive Brackets:**
  - Relief / Tax-Free: First LKR 100,000 / month (0%).
  - Progressive Slabs: 6%, 12%, 18%, 24%, 30%, and 36% for excess.
- **Interactive Calculator:** Simulate monthly APIT tax liability for primary and secondary employment declarations.

#### 13. Payroll Processing Wizard
- **15-Stage Calculation Pipeline:** Validates period, summaries attendance, compiles overtime, deductions, loans, EPF, ETF, APIT, and net pay.
- **Approval & Finalization:** Supports Draft, Calculated, Approved, and Finalized states.
- **Audited Reopening:** If an authorized admin unlocks a finalized payroll run, a mandatory reason is logged to the permanent audit trail.

#### 14. Individual Payslips
- **Professional PDF Generation:** Branded payslips with company name, EPF employer registration number, NIC, and full salary breakdown.
- **Tri-Lingual Headers:** English, Sinhala (වැටුප් පත්‍රිකාව), and Tamil (சம்பள அறிக்கை).
- **Statutory Separation:** Employer EPF (12%) and ETF (3%) are clearly presented in a separate Employer Contribution section.
- **Bulk Generation:** Generate individual PDF payslips for all staff with a single click.

#### 15. Bank Payment Management
- **Disbursement Schedule:** Tracks paid and unpaid salaries.
- **SLIPS / CEFT Bulk CSV Export:** Generates standardized CSV files compatible with Commercial Bank, Bank of Ceylon, Sampath Bank, and Hatton National Bank.

#### 16. Reports & Analytics (Master 11-Sheet Excel Workbook)
Exports an all-inclusive 11-sheet OpenPyXL workbook containing:
1. Final Salary Sheet (All 28 columns with formulas, summary totals & signature lines)
2. Daily Attendance Details
3. Attendance Summary
4. Deductions Breakdown
5. Bonuses and Allowances
6. Loans & Advances Schedule
7. EPF Monthly Return (Form C equivalent)
8. ETF Monthly Remittance Schedule (R1/R4 equivalent)
9. APIT Inland Revenue Summary
10. Total Employer Payroll Cost Analysis
11. Statutory Calendar-Month Contribution Allocation

#### 17. Gratuity & Final Settlements
- **Statutory Compliance:** Implements Payment of Gratuity Act No. 12 of 1983 (minimum 5 years continuous service required; half month's basic per completed year).
- **Settlement Statements:** Compiles unpaid salary, leave encashment, outstanding loans, and gratuity into a single settlement statement.

#### 18. Employee History & Audit Trail
- Historical salary records across all past payroll runs.
- Enterprise security audit logs capturing user actions, timestamps, and reason justifications.

#### 19. Company Settings
- Configure company profile, registration numbers, Labour Department registration, EPF Employer Number, ETF Remittance Reference, and TIN.

#### 20. Backup & Recovery
- One-click compressed ZIP database snapshots.
- Automated integrity verification (`PRAGMA integrity_check`) before database restoration.
