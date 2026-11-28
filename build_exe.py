"""
PyInstaller Executable Build Script.
Builds the standalone offline Windows desktop executable:
SriLankanPayroll.exe
Includes application icon, UI themes, and required dependencies.
Excludes unrelated heavy deep learning libraries (torch, torchvision, scipy, cv2)
to ensure a fast build and compact distribution.
"""

import sys
import subprocess
from pathlib import Path

def build():
    print("Starting PyInstaller build for PayrollManagement.exe...")
    icon_path = Path("resources") / "icons" / "app_icon.ico"
    main_script = Path("payroll_app") / "main.py"

    cmd = [
        sys.executable,
        "-m", "PyInstaller",
        "--name=PayrollManagement",
        "--onedir",
        "--windowed",
        f"--icon={icon_path}",
        "--add-data=resources;resources",
        "--hidden-import=openpyxl",
        "--hidden-import=reportlab",
        "--hidden-import=pandas",
        "--hidden-import=sqlalchemy",
        "--hidden-import=sqlite3",
        "--hidden-import=PySide6.QtCore",
        "--hidden-import=PySide6.QtGui",
        "--hidden-import=PySide6.QtWidgets",
        "--exclude-module=torch",
        "--exclude-module=torchvision",
        "--exclude-module=scipy",
        "--exclude-module=cv2",
        "--exclude-module=sympy",
        "--exclude-module=networkx",
        "--exclude-module=easyocr",
        "--clean",
        "--noconfirm",
        str(main_script)
    ]
    print(f"Running command: {' '.join(cmd)}")
    result = subprocess.run(cmd)
    if result.returncode == 0:
        exe_path = Path("dist") / "PayrollManagement" / "PayrollManagement.exe"
        print(f"[SUCCESS] Standalone Windows EXE built at: {exe_path.resolve()}")
    else:
        print("[ERROR] PyInstaller build failed.")
        sys.exit(result.returncode)

if __name__ == "__main__":
    build()
