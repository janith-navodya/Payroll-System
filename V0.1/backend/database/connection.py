import os
import sys
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional

def get_base_dir() -> Path:
    """Returns the base data directory in APPDATA or local fallback."""
    custom_path = os.environ.get("PAYROLL_DB_PATH")
    if custom_path:
        p = Path(custom_path).parent
        p.mkdir(parents=True, exist_ok=True)
        return p

    if "APPDATA" in os.environ:
        app_dir = Path(os.environ["APPDATA"]) / "SriLankanPayroll"
        try:
            app_dir.mkdir(parents=True, exist_ok=True)
            test_file = app_dir / ".write_test"
            test_file.write_text("ok")
            test_file.unlink()
            return app_dir
        except Exception:
            pass

    # Fallback to local
    local_dir = Path(__file__).resolve().parent.parent / "data"
    local_dir.mkdir(parents=True, exist_ok=True)
    return local_dir

def get_db_path() -> Path:
    custom_path = os.environ.get("PAYROLL_DB_PATH")
    if custom_path:
        return Path(custom_path)
    base = get_base_dir()
    data_dir = base / "data" if (base / "data").exists() or "SriLankanPayroll" in str(base) else base
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir / "payroll.db"

def get_backup_dir() -> Path:
    base = get_base_dir()
    backup_dir = base / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    return backup_dir

def get_documents_backup_dir() -> Path:
    """Returns the user Documents backup directory: C:\\Users\\<user>\\Documents\\PayrollSystem_Backups."""
    candidates = []
    # 1. Standard home Documents
    candidates.append(Path.home() / "Documents" / "PayrollSystem_Backups")
    # 2. Windows USERPROFILE environment variable
    user_prof = os.environ.get("USERPROFILE")
    if user_prof:
        candidates.append(Path(user_prof) / "Documents" / "PayrollSystem_Backups")
    # 3. OneDrive Documents if redirected
    onedrive = os.environ.get("OneDrive")
    if onedrive:
        candidates.append(Path(onedrive) / "Documents" / "PayrollSystem_Backups")

    for cand in candidates:
        try:
            cand.mkdir(parents=True, exist_ok=True)
            return cand
        except Exception:
            continue
    # Fallback to local backup dir
    return get_backup_dir()

def create_pre_migration_backup(reason: str = "auto_pre_migration") -> Optional[str]:
    """Create a safe snapshot of the database before any schema change or restore."""
    db_path = get_db_path()
    if not db_path.exists() or db_path.stat().st_size == 0:
        return None
    backup_dir = get_backup_dir()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = backup_dir / f"payroll_backup_{timestamp}_{reason}.db"
    try:
        shutil.copy2(db_path, backup_file)
        return str(backup_file)
    except Exception as e:
        print(f"Warning: could not create pre-migration backup: {e}")
        return None

def get_connection(db_path: Optional[str] = None) -> sqlite3.Connection:
    target = Path(db_path) if db_path else get_db_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    
    # If db does not exist, check if we have a seed / backup available
    if not target.exists() or target.stat().st_size == 0:
        seed_candidates = [
            Path(__file__).resolve().parent.parent.parent / "original_payroll_backup.db",
            Path(__file__).resolve().parent.parent / "original_payroll_backup.db",
        ]
        for sc in seed_candidates:
            if sc.exists() and sc.stat().st_size > 0:
                try:
                    shutil.copy2(sc, target)
                    break
                except Exception:
                    pass

    conn = sqlite3.connect(str(target), timeout=30.0)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.row_factory = sqlite3.Row
    return conn
