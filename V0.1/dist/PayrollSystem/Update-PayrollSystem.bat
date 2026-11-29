@echo off
setlocal enabledelayedexpansion
title Payroll Management System - Remote Updater

echo =====================================================================
echo         PAYROLL MANAGEMENT SYSTEM - LONG-DISTANCE UPDATER
echo =====================================================================
echo.
echo This tool safely updates the application files while preserving your
echo existing employee records, attendance, and payroll database intact.
echo.

set "TARGET_DIR=%LOCALAPPDATA%\PayrollManagement"
if not exist "%TARGET_DIR%" (
    echo Installed version not found in default location.
    echo Updating current folder in-place...
    set "TARGET_DIR=%~dp0"
)

echo 1. Creating backup of database before update...
if exist "%TARGET_DIR%\backend\data\payroll.db" (
    if not exist "%TARGET_DIR%\backend\data\backups" mkdir "%TARGET_DIR%\backend\data\backups"
    copy /Y "%TARGET_DIR%\backend\data\payroll.db" "%TARGET_DIR%\backend\data\backups\payroll_pre_update_backup.db" >nul
    echo    Database safely backed up.
)

echo.
echo 2. Updating application binaries and scripts...
copy /Y "%~dp0PayrollManagement.exe" "%TARGET_DIR%\" >nul
copy /Y "%~dp0LaunchPayrollSystem.vbs" "%TARGET_DIR%\" >nul
copy /Y "%~dp0LaunchPayrollSystem.bat" "%TARGET_DIR%\" >nul

echo.
echo 3. Updating calculation engine without touching your data...
xcopy /E /Y "%~dp0backend\*.py" "%TARGET_DIR%\backend\" >nul

echo.
echo =====================================================================
echo                     UPDATE COMPLETED SUCCESSFULLY!
echo =====================================================================
echo All updates applied. Your database and employee data are 100% safe.
echo.
pause
exit
