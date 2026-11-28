# SRI LANKAN PAYROLL MANAGEMENT SYSTEM
## Installation and Deployment Guide

---

### 1. System Requirements

- **Operating System:** Windows 10 (64-bit), Windows 11 (64-bit), or Windows Server 2016+
- **Architecture:** x64
- **Internet Access:** **None required (100% Fully Offline Desktop Software)**
- **Hardware Minimums:**
  - Processor: 1.6 GHz dual-core or faster
  - RAM: 4 GB minimum (8 GB recommended)
  - Disk Space: 300 MB free space
  - Resolution: 1366x768 minimum (fully optimized for 1600x900 and 1920x1080 Full HD)

---

### 2. Standalone Windows Executable Deployment (Recommended)

1. Locate the standalone build folder:
   ```
   dist/PayrollManagement/
   ```
2. Double-click:
   ```
   PayrollManagement.exe
   ```
3. The application will start in maximized window mode.
4. **Desktop Shortcut:** Right-click `PayrollManagement.exe` -> **Send to** -> **Desktop (create shortcut)**.

---

### 3. Developer / Source Code Setup

If running from Python source:
```powershell
# 1. Ensure Python 3.12 or compatible is installed
python --version

# 2. Install requirements
pip install -r requirements.txt

# 3. Launch the desktop software
python -m payroll_app.main
```

To build the executable yourself:
```powershell
python build_exe.py
```

---

### 4. Database Safety and Offline Persistence

- **Database Engine:** SQLite 3 with Write-Ahead Logging (`WAL`) mode enabled.
- **AppData Directory:**
  The active database is stored safely in the user's AppData roaming directory:
  ```
  %APPDATA%\SriLankanPayroll\data\payroll.db
  ```
  *(With portable mode fallback to `.payroll_data\data\payroll.db` if roaming AppData is unavailable).*
- **Automatic Initialization:**
  On the first launch, tables and statutory rates are automatically created. No manual SQL scripts are required.
- **Data Protection:**
  The database is never deleted or overwritten during application updates or rebuilds.

---

### 5. Moving to Another Windows PC

To transfer the entire software and company records to a new computer:
1. Copy the `dist/PayrollManagement/` folder to a USB flash drive.
2. Inside the application on the old PC, go to **Settings** -> **Group D (Database Management)** -> click **[ BACKUP DATABASE NOW ]**.
3. Copy the resulting ZIP backup file from the backup folder onto the USB drive.
4. Paste the `PayrollManagement` folder onto the new PC.
5. Launch `PayrollManagement.exe` on the new PC.
6. In **Settings** -> **Group D**, click **[ RESTORE DATABASE ]** and select the ZIP file from your USB drive. All employee, attendance, and payroll records are restored instantly.
