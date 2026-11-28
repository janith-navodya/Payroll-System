"""
Database Backup and Restoration Service.
Provides offline SQLite database backups, ZIP archiving, restore capabilities,
integrity checks, and history logging.
"""

import shutil
import zipfile
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from ..core.config import DEFAULT_DB_PATH, BACKUP_DIR
from ..database.connection import DatabaseManager
from ..core.audit import AuditService


class BackupService:
    @staticmethod
    def create_backup(backup_type: str = "Manual", notes: str = "") -> Path:
        """
        Create a consistent snapshot of the SQLite database using SQLite Online Backup API.
        Compresses snapshot into a timestamped ZIP archive.
        """
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"payroll_backup_{timestamp}.zip"
        backup_filepath = BACKUP_DIR / backup_filename

        temp_db_path = BACKUP_DIR / f"temp_{timestamp}.db"

        # Safe SQLite online backup
        source_conn = DatabaseManager.get_connection()
        dest_conn = sqlite3.connect(str(temp_db_path))
        with dest_conn:
            source_conn.backup(dest_conn)
        dest_conn.close()
        source_conn.close()

        # Compress into zip
        with zipfile.ZipFile(backup_filepath, "w", zipfile.ZIP_DEFLATED) as zipf:
            zipf.write(temp_db_path, arcname="payroll.db")

        # Cleanup temp uncompressed file
        if temp_db_path.exists():
            temp_db_path.unlink()

        file_size = backup_filepath.stat().st_size

        # Record in backup history
        sql = """
            INSERT INTO backup_history (backup_date, backup_path, file_size_bytes, backup_type, status, notes)
            VALUES (CURRENT_TIMESTAMP, ?, ?, ?, 'Success', ?)
        """
        DatabaseManager.execute_insert(sql, (str(backup_filepath), file_size, backup_type, notes))
        AuditService.log("BACKUP_CREATED", "backup_history", None, None, str(backup_filepath), f"Size: {file_size} bytes")

        return backup_filepath

    @staticmethod
    def get_backup_history() -> List[Dict[str, Any]]:
        return DatabaseManager.execute_query("SELECT * FROM backup_history ORDER BY backup_date DESC")

    @staticmethod
    def restore_database(backup_zip_path: Path) -> bool:
        """
        Restore database from a ZIP archive.
        Verifies archive integrity before replacing active database.
        """
        if not Path(backup_zip_path).exists():
            raise FileNotFoundError(f"Backup file not found: {backup_zip_path}")

        # Verify zip contains payroll.db
        with zipfile.ZipFile(backup_zip_path, "r") as zipf:
            names = zipf.namelist()
            if "payroll.db" not in names:
                raise ValueError("Corrupt backup archive: payroll.db not found.")

            # Extract to temporary path and check sqlite integrity
            temp_restore = BACKUP_DIR / "temp_restore.db"
            zipf.extract("payroll.db", path=BACKUP_DIR)
            (BACKUP_DIR / "payroll.db").rename(temp_restore)

            # Test integrity
            test_conn = sqlite3.connect(str(temp_restore))
            cur = test_conn.cursor()
            cur.execute("PRAGMA integrity_check;")
            res = cur.fetchone()
            test_conn.close()

            if not res or res[0] != "ok":
                if temp_restore.exists():
                    temp_restore.unlink()
                raise ValueError(f"Database integrity check failed: {res}")

            # Overwrite active DB
            shutil.copy2(temp_restore, DEFAULT_DB_PATH)
            if temp_restore.exists():
                temp_restore.unlink()

        AuditService.log("DATABASE_RESTORED", "database", None, None, str(backup_zip_path), "Restored from backup")
        return True
