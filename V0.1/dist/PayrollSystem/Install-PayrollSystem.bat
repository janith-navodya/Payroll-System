@echo off
setlocal enabledelayedexpansion
title Payroll Management System - Installer

echo =====================================================================
echo           PAYROLL MANAGEMENT SYSTEM - SETUP INSTALLER
echo =====================================================================
echo.
echo Installing Payroll Management System to your computer...
echo.

set "TARGET_DIR=%LOCALAPPDATA%\PayrollManagement"

echo 1. Creating application directory at:
echo    "%TARGET_DIR%"
if not exist "%TARGET_DIR%" mkdir "%TARGET_DIR%"

echo.
echo 2. Copying system files...
xcopy /E /Y /I "%~dp0*" "%TARGET_DIR%\" >nul

echo.
echo 3. Creating Windows Desktop Shortcut...
set "VBS_SCRIPT=%TEMP%\CreateShortcut_%RANDOM%.vbs"
echo Set oWS = WScript.CreateObject("WScript.Shell") >> "%VBS_SCRIPT%"
echo sLinkFile = oWS.SpecialFolders("Desktop") ^& "\Payroll Management System.lnk" >> "%VBS_SCRIPT%"
echo Set oLink = oWS.CreateShortcut(sLinkFile) >> "%VBS_SCRIPT%"
echo oLink.TargetPath = "%TARGET_DIR%\LaunchPayrollSystem.vbs" >> "%VBS_SCRIPT%"
echo oLink.WorkingDirectory = "%TARGET_DIR%" >> "%VBS_SCRIPT%"
echo oLink.Description = "Payroll Management System" >> "%VBS_SCRIPT%"
echo oLink.IconLocation = "%TARGET_DIR%\PayrollManagement.exe,0" >> "%VBS_SCRIPT%"
echo oLink.Save >> "%VBS_SCRIPT%"
cscript //nologo "%VBS_SCRIPT%"
del "%VBS_SCRIPT%" 2>nul

echo.
echo 4. Creating Start Menu Shortcut...
set "VBS_SCRIPT2=%TEMP%\CreateStartMenu_%RANDOM%.vbs"
echo Set oWS = WScript.CreateObject("WScript.Shell") >> "%VBS_SCRIPT2%"
echo sLinkFile = oWS.SpecialFolders("Programs") ^& "\Payroll Management System.lnk" >> "%VBS_SCRIPT2%"
echo Set oLink = oWS.CreateShortcut(sLinkFile) >> "%VBS_SCRIPT2%"
echo oLink.TargetPath = "%TARGET_DIR%\LaunchPayrollSystem.vbs" >> "%VBS_SCRIPT2%"
echo oLink.WorkingDirectory = "%TARGET_DIR%" >> "%VBS_SCRIPT2%"
echo oLink.Description = "Payroll Management System" >> "%VBS_SCRIPT2%"
echo oLink.IconLocation = "%TARGET_DIR%\PayrollManagement.exe,0" >> "%VBS_SCRIPT2%"
echo oLink.Save >> "%VBS_SCRIPT2%"
cscript //nologo "%VBS_SCRIPT2%"
del "%VBS_SCRIPT2%" 2>nul

echo.
echo =====================================================================
echo               INSTALLATION COMPLETED SUCCESSFULLY!
echo =====================================================================
echo.
echo A shortcut 'Payroll Management System' has been placed on your Desktop.
echo You can also start the system anytime from your Windows Start Menu.
echo.
echo Press any key to launch Payroll Management System now...
pause >nul

start "" "%TARGET_DIR%\LaunchPayrollSystem.vbs"
exit
