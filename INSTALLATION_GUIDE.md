# SRI LANKAN PAYROLL, HR & EMPLOYEE MANAGEMENT SYSTEM
## Installation and Deployment Guide

---

### 1. System Requirements

- **Operating System:** Windows 10, Windows 11, or Windows Server 2016+ (64-bit)
- **Architecture:** x64
- **Internet Connection:** **None required (100% Offline Application)**
- **Disk Space:** 300 MB for application files and local database
- **Memory (RAM):** 4 GB minimum (8 GB recommended)
- **Display Resolution:** 1366x768 minimum (supports Full HD and 4K displays with DPI scaling)

---

### 2. Deployment Options

#### Option A: Running Standalone Windows Executable (Recommended for End-Users)
1. Navigate to the release directory:
   ```
   dist/SriLankanPayroll/
   ```
2. Double-click `SriLankanPayroll.exe`.
3. The application will start in maximized mode.
4. You can create a desktop shortcut by right-clicking `SriLankanPayroll.exe` -> **Send to** -> **Desktop (create shortcut)**.

#### Option B: Running from Source Code (For Developers & System Administrators)
1. Prerequisites:
   - Python 3.12 or compatible (3.12 - 3.13)
2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
3. Launch the desktop application:
   ```powershell
   python -m payroll_app.main
   ```

---

### 3. Database Storage & Offline Data Durability

- **Database Engine:** SQLite 3 with Write-Ahead Logging (`WAL`) mode enabled.
- **Data Location:** 
  To ensure write safety and prevent permission issues when installed in `C:\Program Files`, the database is persisted outside the application directory at:
  ```
  %APPDATA%\SriLankanPayroll\data\payroll.db
  ```
  *(With automatic fallback to `.payroll_data` in portable mode).*
- **Automatic Initialization:**
  On first launch, the software automatically executes DDL schemas, creates foreign keys and performance indexes, and seeds the default company profile, administrative accounts, statutory rates, and sample employee records.

---

### 4. Portable Deployment to Another Windows PC

To transfer the entire software, database, and historical payroll records to a separate Windows computer:
1. Copy the `dist/SriLankanPayroll` directory to an external USB drive.
2. In the application, navigate to **Backup & Recovery** and click **"Create Backup Snapshot Now"**.
3. Copy the generated `.zip` backup from `%APPDATA%\SriLankanPayroll\backups\` to the USB drive.
4. On the target computer, open `SriLankanPayroll.exe`, go to **Backup & Recovery**, and click **"Restore from Backup File"** to load all records instantly.

---

### 5. Default User Accounts and Credentials

| Username | Default Password | Role | Access Scope |
| :--- | :--- | :--- | :--- |
| `admin` | `admin123` | **Administrator** | Full system control, approvals, settings & backups |
| `hrmanager` | `hr123` | **HR Manager** | Employee lifecycle, attendance & leave approvals |
| `payroll` | `pay123` | **Payroll Officer** | Attendance, salary structures, payroll calculations |
| `accountant` | `acc123` | **Accountant** | Financial review, payroll approval, bank disbursements |
| `viewer` | `view123` | **Viewer** | Read-only reporting and audit viewing |

*Note: Passwords are encrypted using salted PBKDF2-HMAC-SHA256.*
