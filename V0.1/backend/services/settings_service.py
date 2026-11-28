import sqlite3
from typing import Dict, Any
from ..database.connection import get_connection, get_db_path, get_backup_dir

class SettingsService:
    @staticmethod
    def get_settings() -> Dict[str, Any]:
        conn = get_connection()
        try:
            # Company
            comp = conn.execute("SELECT * FROM companies LIMIT 1").fetchone()
            comp_dict = dict(comp) if comp else {}

            # Shift
            shift = conn.execute("SELECT * FROM shifts WHERE id = 1").fetchone()
            shift_dict = dict(shift) if shift else {}

            # App settings
            rows = conn.execute("SELECT key, value FROM app_settings").fetchall()
            settings_map = {r["key"]: r["value"] for r in rows}

            return {
                "company": comp_dict,
                "shift": shift_dict,
                "settings": settings_map,
                "db_path": str(get_db_path()),
                "backup_dir": str(get_backup_dir())
            }
        finally:
            conn.close()

    @staticmethod
    def update_settings(data: Dict[str, Any]) -> bool:
        conn = get_connection()
        try:
            with conn:
                # 1. Update company info
                comp_data = data.get("company", {})
                if comp_data:
                    conn.execute("""
                        UPDATE companies SET
                            name = ?, registered_name = ?, registration_number = ?,
                            address = ?, phone = ?, email = ?, epf_employer_no = ?,
                            bank_name = ?, bank_branch = ?, bank_account_no = ?,
                            payroll_currency = ?, currency_symbol = ?, updated_at = CURRENT_TIMESTAMP
                        WHERE id = 1
                    """, (
                        comp_data.get("name", "Ceylon Business Solutions (Pvt) Ltd"),
                        comp_data.get("registered_name"),
                        comp_data.get("registration_number"),
                        comp_data.get("address"),
                        comp_data.get("phone"),
                        comp_data.get("email"),
                        comp_data.get("epf_employer_no"),
                        comp_data.get("bank_name"),
                        comp_data.get("bank_branch"),
                        comp_data.get("bank_account_no"),
                        comp_data.get("payroll_currency", "LKR"),
                        comp_data.get("currency_symbol", "Rs.")
                    ))

                # 2. Update default shift info
                shift_data = data.get("shift", {})
                if shift_data:
                    conn.execute("""
                        UPDATE shifts SET
                            name = ?, start_time = ?, end_time = ?,
                            working_hours = ?, ot_start_time = ?, ot_multiplier = ?
                        WHERE id = 1
                    """, (
                        shift_data.get("name", "Standard Day Shift"),
                        shift_data.get("start_time", "08:00"),
                        shift_data.get("end_time", "17:00"),
                        float(shift_data.get("working_hours") or 8.0),
                        shift_data.get("ot_start_time", "17:00"),
                        float(shift_data.get("ot_multiplier") or 1.5)
                    ))

                # 3. Update app_settings key-values
                custom_settings = data.get("settings", {})
                for k, v in custom_settings.items():
                    conn.execute("""
                        INSERT INTO app_settings (key, value, updated_at) VALUES (?, ?, CURRENT_TIMESTAMP)
                        ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = CURRENT_TIMESTAMP
                    """, (k, str(v)))

            return True
        finally:
            conn.close()
