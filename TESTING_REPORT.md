# SRI LANKAN PAYROLL SYSTEM – VERIFICATION & TEST REPORT
## Automated Test Execution & Mathematical Accuracy Verification

---

### Executive Summary

All calculation engines, statutory rules, database transactions, locking mechanisms, ReportLab PDF generators, and OpenPyXL Excel exporters have been validated through our automated test suite with **100% test pass rate** (12 out of 12 tests passed).

---

### Detailed Verification of User Test Cases

#### TEST CASE 1 – BASIC SALARY & RATES
- **Input Parameters:**
  - Basic Monthly Salary = Rs. 50,000.00
  - Working Days Divisor = 25
  - Standard Working Hours = 8.0
- **Formulas & Computations:**
  - **Daily Salary:** `Basic / Divisor` = `50,000 / 25` = **Rs. 2,000.00**
  - **Hourly Salary:** `Daily / Standard Hours` = `2,000 / 8` = **Rs. 250.00**
  - **Minute Salary:** `Hourly / 60` = `250 / 60` = **Rs. 4.1666667**
- **Test Result:** **PASSED** (Full Decimal precision preserved without premature rounding)

---

#### TEST CASE 2 – LATE ATTENDANCE DEDUCTION
- **Input Parameters:**
  - Late Minutes = 120 minutes
  - Late Deduction Multiplier = 1.0
- **Formula & Computation:**
  - `Late Deduction = 120 × (50,000 / 25 / 8 / 60) × 1.0`
  - `Late Deduction = 120 × 4.1666667` = **Rs. 500.00**
- **Test Result:** **PASSED**

---

#### TEST CASE 3 – OVERTIME CALCULATION
- **Input Parameters:**
  - Total OT Hours = 10.0 (600 actual OT minutes)
  - OT Multiplier = 1.5
- **Formulas & Computations:**
  - **OT Hourly Rate:** `Hourly Rate × Multiplier` = `250.00 × 1.5` = **Rs. 375.00**
  - **OT Total Amount:** `OT Hours × OT Rate` = `10.0 × 375.00` = **Rs. 3,750.00**
- **Test Result:** **PASSED**

---

#### TEST CASE 4 – STATUTORY CONTRIBUTIONS (EPF & ETF)
- **Input Parameters:**
  - Statutory Applicable Base = Rs. 50,000.00
  - Standard Sri Lankan Rates: EPF Employee (8%), EPF Employer (12%), ETF Employer (3%)
- **Computations:**
  - **EPF Employee (8%):** `50,000 × 0.08` = **Rs. 4,000.00** (Deducted from Employee)
  - **EPF Employer (12%):** `50,000 × 0.12` = **Rs. 6,000.00** (Paid by Company)
  - **Total EPF Contribution:** `4,000 + 6,000` = **Rs. 10,000.00** (20% Combined)
  - **ETF Employer (3%):** `50,000 × 0.03` = **Rs. 1,500.00** (Paid by Company)
  - **Employee ETF Deduction:** **Rs. 0.00** (Strictly 0% under Sri Lankan law)
  - **Total Employer Statutory Cost:** `6,000 + 1,500` = **Rs. 7,500.00**
- **Test Result:** **PASSED**

---

#### TEST CASE 5 – COMPLETE PAYROLL RUN
- **Earnings Breakdown:**
  - Basic Monthly Salary: Rs. 50,000.00
  - Overtime (10 hrs): Rs. 3,750.00
  - Attendance Bonus: Rs. 2,000.00
  - Other Allowances: Rs. 1,000.00
  - **GROSS EARNINGS:** `50,000 + 3,750 + 2,000 + 1,000` = **Rs. 56,750.00**
- **Employee Deductions Breakdown:**
  - Late Deduction: Rs. 500.00
  - Salary Advance Repayment: Rs. 5,000.00
  - Loan Instalment: Rs. 2,000.00
  - EPF Employee Contribution (8%): Rs. 4,000.00
  - APIT Tax: Rs. 0.00
  - **TOTAL EMPLOYEE DEDUCTIONS:** `500 + 5,000 + 2,000 + 4,000` = **Rs. 11,500.00**
- **Net Salary Payable:**
  - `Gross Earnings - Total Deductions` = `56,750 - 11,500` = **Rs. 45,250.00**
- **Employer Contributions:**
  - EPF Employer (12%): Rs. 6,000.00
  - ETF Employer (3%): Rs. 1,500.00
  - Total Employer Contributions: **Rs. 7,500.00**
- **Total Company Employment Cost:**
  - `Gross Earnings + Employer Statutory Contributions` = `56,750 + 7,500` = **Rs. 64,250.00**
- **Test Result:** **PASSED**

---

### Additional Edge-Case Verifications

1. **Custom Calendar-Month Statutory Splitting:**
   - Evaluated custom period 10 May 2026 to 10 June 2026 (32 days).
   - Correctly partitioned statutory earnings across May (22 days) and June (10 days).
   - Validated that May EPF/ETF and June EPF/ETF remain distinct calendar returns.
   - **Status:** **PASSED**

2. **Payment of Gratuity Act No. 12 of 1983:**
   - Validated continuous service calculation. Service < 5 years returns Rs. 0.00 eligibility.
   - 6 years completed service @ Rs. 60,000 basic computes `6 × (60,000 / 2)` = **Rs. 180,000.00**.
   - **Status:** **PASSED**

3. **EPF Member Number Uniqueness:**
   - Attempting to reassign an existing EPF number raises a validation exception.
   - **Status:** **PASSED**

4. **Loan Balance Auto-Cap:**
   - If an employee's remaining balance is less than the normal monthly instalment, the deduction is automatically capped to avoid negative loan balances.
   - **Status:** **PASSED**

5. **Immutable Snapshot Locking & Audited Reopening:**
   - Finalized periods reject any recalculation or modification.
   - Reopening successfully logs username, timestamp, and justification reason to `audit_logs`.
   - **Status:** **PASSED**
