import shutil
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from ..database.connection import get_db_path, get_backup_dir, get_connection

class BackupService:
    @staticmethod
    def create_backup(backup_type: str = "Manual", notes: Optional[str] = None) -> Dict[str, Any]:
        db_path = get_db_path()
        if not db_path.exists():
            return {"success": False, "message": "Database file not found."}

        backup_dir = get_backup_dir()
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        target_name = f"payroll_backup_{ts}_{backup_type.lower()}.db"
        dest = backup_dir / target_name

        try:
            shutil.copy2(db_path, dest)
            size_bytes = dest.stat().st_size

            conn = get_connection()
            with conn:
                conn.execute("""
                    INSERT INTO backup_history (backup_path, file_size_bytes, backup_type, status, notes)
                    VALUES (?, ?, ?, 'Success', ?)
                """, (str(dest), size_bytes, backup_type, notes or "Manual system backup"))
            conn.close()

            return {
                "success": True,
                "backup_path": str(dest),
                "filename": target_name,
                "size_kb": round(size_bytes / 1024.0, 1),
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
        except Exception as e:
            return {"success": False, "message": f"Backup failed: {str(e)}"}

    @staticmethod
    def list_backups() -> List[Dict[str, Any]]:
        backup_dir = get_backup_dir()
        files = list(backup_dir.glob("*.db"))
        files.sort(key=lambda f: f.stat().st_mtime, reverse=True)
        results = []
        for f in files:
            stat = f.stat()
            results.append({
                "filename": f.name,
                "path": str(f),
                "size_kb": round(stat.st_size / 1024.0, 1),
                "modified": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
            })
        return results

    @staticmethod
    def restore_backup(source_path: str) -> Dict[str, Any]:
        src = Path(source_path)
        if not src.exists():
            return {"success": False, "message": f"Source backup {source_path} does not exist."}

        # 1. ALWAYS make a safety snapshot of current database before restoring!
        safety_res = BackupService.create_backup(backup_type="Safety_Pre_Restore", notes="Automatic snapshot before restoring database")
        if not safety_res.get("success"):
            return {"success": False, "message": f"Safety pre-restore backup failed: {safety_res.get('message')}"}

        db_path = get_db_path()
        try:
            shutil.copy2(src, db_path)
            return {
                "success": True,
                "message": f"Database successfully restored from {src.name}. Safety snapshot created at {safety_res.get('filename')}."
            }
        except Exception as e:
            return {"success": False, "message": f"Restore failed: {str(e)}"}
