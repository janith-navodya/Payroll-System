; Payroll Management System - NSIS Installer Script
; Professional Windows Setup Wizard

!include "MUI2.nsh"
!include "FileFunc.nsh"

; General Configuration
Name "Payroll Management System"
OutFile "setup\PayrollSystem_Setup.exe"
InstallDir "$LOCALAPPDATA\PayrollManagement"
InstallDirRegKey HKCU "Software\PayrollManagementSystem" "InstallLocation"
RequestExecutionLevel user
SetCompressor /SOLID lzma

; Interface Configuration
!define MUI_ABORTWARNING
!define MUI_ICON "frontend\Resources\app.ico"
!define MUI_UNICON "frontend\Resources\app.ico"
!define MUI_FINISHPAGE_RUN "$INSTDIR\LaunchPayrollSystem.vbs"
!define MUI_FINISHPAGE_RUN_TEXT "Launch Payroll Management System"

; Wizard Pages
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_COMPONENTS
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

; Uninstaller Pages
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES

; Languages
!insertmacro MUI_LANGUAGE "English"

; Installer Sections
Section "Application Files (Required)" SecCore
    SectionIn RO
    SetOutPath "$INSTDIR"

    ; Copy core files from dist/PayrollSystem
    File "dist\PayrollSystem\PayrollManagement.exe"
    File "dist\PayrollSystem\LaunchPayrollSystem.vbs"
    File "dist\PayrollSystem\LaunchPayrollSystem.bat"
    File "dist\PayrollSystem\Update-PayrollSystem.bat"
    File "dist\PayrollSystem\app.ico"
    File "dist\PayrollSystem\app.png"

    ; Copy backend files and directories recursively
    SetOutPath "$INSTDIR\backend"
    File /r "dist\PayrollSystem\backend\*.*"

    ; Create backup data folder in user Documents after installation
    CreateDirectory "$DOCUMENTS\PayrollSystem_Backups"
    IfFileExists "$INSTDIR\backend\data\payroll.db" 0 +2
    CopyFiles /SILENT "$INSTDIR\backend\data\payroll.db" "$DOCUMENTS\PayrollSystem_Backups\payroll_initial_backup.db"

    ; Write registry keys for install location & app info
    WriteRegStr HKCU "Software\PayrollManagementSystem" "InstallLocation" "$INSTDIR"
    WriteRegStr HKCU "Software\PayrollManagementSystem" "BackupLocation" "$DOCUMENTS\PayrollSystem_Backups"
    WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\PayrollManagementSystem" "DisplayName" "Payroll Management System"
    WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\PayrollManagementSystem" "UninstallString" "$INSTDIR\Uninstall.exe"
    WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\PayrollManagementSystem" "DisplayIcon" "$INSTDIR\app.ico"
    WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\PayrollManagementSystem" "Publisher" "Ceylon Business Solutions"
    WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\PayrollManagementSystem" "DisplayVersion" "1.3.0"

    ; Create uninstaller
    WriteUninstaller "$INSTDIR\Uninstall.exe"
SectionEnd

Section "Create Desktop Shortcut" SecDesktop
    SetOutPath "$INSTDIR"
    CreateShortcut "$DESKTOP\Payroll Management System.lnk" "$INSTDIR\LaunchPayrollSystem.vbs" "" "$INSTDIR\app.ico" 0
SectionEnd

Section "Create Start Menu Shortcut" SecStartMenu
    SetOutPath "$INSTDIR"
    CreateDirectory "$SMPROGRAMS\Payroll Management System"
    CreateShortcut "$SMPROGRAMS\Payroll Management System\Payroll Management System.lnk" "$INSTDIR\LaunchPayrollSystem.vbs" "" "$INSTDIR\app.ico" 0
    CreateShortcut "$SMPROGRAMS\Payroll Management System\Payroll Backups Folder.lnk" "$DOCUMENTS\PayrollSystem_Backups" "" "$WINDIR\explorer.exe" 0
    CreateShortcut "$SMPROGRAMS\Payroll Management System\Uninstall.lnk" "$INSTDIR\Uninstall.exe" "" "$INSTDIR\Uninstall.exe" 0
SectionEnd

; Section descriptions
LangString DESC_SecCore ${LANG_ENGLISH} "The essential Payroll Management System binaries, application icon, and calculation backend."
LangString DESC_SecDesktop ${LANG_ENGLISH} "Place an application shortcut with custom logo on your Windows desktop."
LangString DESC_SecStartMenu ${LANG_ENGLISH} "Add shortcuts and quick access to the Documents backup folder in Windows Start Menu."

!insertmacro MUI_FUNCTION_DESCRIPTION_BEGIN
    !insertmacro MUI_DESCRIPTION_TEXT ${SecCore} $(DESC_SecCore)
    !insertmacro MUI_DESCRIPTION_TEXT ${SecDesktop} $(DESC_SecDesktop)
    !insertmacro MUI_DESCRIPTION_TEXT ${SecStartMenu} $(DESC_SecStartMenu)
!insertmacro MUI_FUNCTION_DESCRIPTION_END

; Uninstaller Section
Section "Uninstall"
    ; Remove shortcuts
    Delete "$DESKTOP\Payroll Management System.lnk"
    Delete "$SMPROGRAMS\Payroll Management System\Payroll Management System.lnk"
    Delete "$SMPROGRAMS\Payroll Management System\Payroll Backups Folder.lnk"
    Delete "$SMPROGRAMS\Payroll Management System\Uninstall.lnk"
    RMDir "$SMPROGRAMS\Payroll Management System"

    ; Remove application files
    Delete "$INSTDIR\PayrollManagement.exe"
    Delete "$INSTDIR\LaunchPayrollSystem.vbs"
    Delete "$INSTDIR\LaunchPayrollSystem.bat"
    Delete "$INSTDIR\Update-PayrollSystem.bat"
    Delete "$INSTDIR\app.ico"
    Delete "$INSTDIR\app.png"
    Delete "$INSTDIR\Uninstall.exe"
    Delete "$INSTDIR\error.log"

    ; Clean backend files
    Delete "$INSTDIR\backend\server.exe"
    RMDir /r "$INSTDIR\backend\engines"
    RMDir /r "$INSTDIR\backend\services"
    RMDir /r "$INSTDIR\backend\database"
    RMDir /r "$INSTDIR\backend\tests"

    ; Remove registry keys
    DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\PayrollManagementSystem"
    DeleteRegKey HKCU "Software\PayrollManagementSystem"

    ; Remove instdir if empty (preserves user data in Documents\PayrollSystem_Backups)
    RMDir "$INSTDIR\backend"
    RMDir "$INSTDIR"
SectionEnd
