import os
import sys
import json
import threading
import urllib.parse
from http.server import HTTPServer, BaseHTTPRequestHandler
from socketserver import ThreadingMixIn
from datetime import datetime
from typing import Dict, Any

# Ensure both backend and its parent directory are on sys.path
backend_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(backend_dir)
for p in (backend_dir, parent_dir):
    if p not in sys.path:
        sys.path.insert(0, p)

try:
    from backend.database.schema import init_database
    from backend.services.employee_service import EmployeeService
    from backend.services.attendance_service import AttendanceService
    from backend.services.period_service import PeriodService
    from backend.services.deduction_service import DeductionService
    from backend.services.bonus_service import BonusService
    from backend.services.payroll_service import PayrollService
    from backend.services.excel_service import ExcelService
    from backend.services.report_service import ReportService
    from backend.services.backup_service import BackupService
    from backend.services.settings_service import SettingsService
except ImportError:
    from database.schema import init_database
    from services.employee_service import EmployeeService
    from services.attendance_service import AttendanceService
    from services.period_service import PeriodService
    from services.deduction_service import DeductionService
    from services.bonus_service import BonusService
    from services.payroll_service import PayrollService
    from services.excel_service import ExcelService
    from services.report_service import ReportService
    from services.backup_service import BackupService
    from services.settings_service import SettingsService

class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True

class PayrollApiHandler(BaseHTTPRequestHandler):
    def _send_json(self, data: Any, status: int = 200):
        try:
            body = json.dumps(data, default=str).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def _read_json(self) -> Dict[str, Any]:
        content_length = int(self.headers.get("Content-Length", 0))
        if content_length > 0:
            raw = self.rfile.read(content_length).decode("utf-8")
            return json.loads(raw)
        return {}

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        url = urllib.parse.urlparse(self.path)
        path = url.path.rstrip("/")
        params = urllib.parse.parse_qs(url.query)

        try:
            if path == "/api/health":
                self._send_json({"status": "ok", "app": "PayrollBackend", "version": "1.0.0"})
            
            elif path == "/api/dashboard":
                data = ReportService.get_dashboard_summary()
                self._send_json({"success": True, "data": data})

            elif path == "/api/employees":
                search = params.get("search", [None])[0]
                status = params.get("status", [None])[0]
                data = EmployeeService.list_employees(search, status)
                self._send_json({"success": True, "data": data})

            elif path.startswith("/api/employees/") and path.endswith("/history"):
                parts = path.split("/")
                emp_id = int(parts[3])
                data = EmployeeService.get_employee_history(emp_id)
                self._send_json({"success": True, "data": data})

            elif path.startswith("/api/employees/"):
                parts = path.split("/")
                emp_id = int(parts[3])
                data = EmployeeService.get_employee(emp_id)
                if data:
                    self._send_json({"success": True, "data": data})
                else:
                    self._send_json({"success": False, "message": "Employee not found"}, 404)

            elif path == "/api/attendance/daily":
                t_date = params.get("date", [datetime.now().strftime("%Y-%m-%d")])[0]
                data = AttendanceService.get_daily_sheet(t_date)
                self._send_json({"success": True, "data": data, "date": t_date})

            elif path == "/api/attendance/range":
                s_date = params.get("start", ["2020-01-01"])[0]
                e_date = params.get("end", ["2030-12-31"])[0]
                emp_id = int(params.get("employee_id", [0])[0]) or None
                data = AttendanceService.get_attendance_range(s_date, e_date, emp_id)
                self._send_json({"success": True, "data": data})

            elif path == "/api/periods":
                data = PeriodService.list_periods()
                self._send_json({"success": True, "data": data})

            elif path.startswith("/api/periods/"):
                p_id = int(path.split("/")[3])
                data = PeriodService.get_period(p_id)
                if data:
                    self._send_json({"success": True, "data": data})
                else:
                    self._send_json({"success": False, "message": "Period not found"}, 404)

            elif path == "/api/deductions":
                p_id = int(params.get("period_id", [0])[0]) or None
                emp_id = int(params.get("employee_id", [0])[0]) or None
                data = DeductionService.list_deductions(p_id, emp_id)
                self._send_json({"success": True, "data": data})

            elif path == "/api/bonuses":
                p_id = int(params.get("period_id", [0])[0]) or None
                emp_id = int(params.get("employee_id", [0])[0]) or None
                data = BonusService.list_bonuses(p_id, emp_id)
                self._send_json({"success": True, "data": data})

            elif path == "/api/payroll/preview":
                p_id = int(params.get("period_id", [0])[0])
                if not p_id:
                    self._send_json({"success": False, "message": "period_id parameter is required"}, 400)
                    return
                data = PayrollService.calculate_payroll_preview(p_id)
                self._send_json({"success": True, "data": data})

            elif path == "/api/payroll/approved":
                p_id = int(params.get("period_id", [0])[0])
                data = PayrollService.get_approved_payroll(p_id)
                self._send_json({"success": True, "data": data})

            elif path == "/api/reports":
                rep_type = params.get("type", ["payroll_summary"])[0]
                p_id = int(params.get("period_id", [0])[0]) or None
                s_date = params.get("start", [None])[0]
                e_date = params.get("end", [None])[0]
                data = ReportService.get_report_data(rep_type, p_id, s_date, e_date)
                self._send_json({"success": True, "data": data})

            elif path == "/api/settings":
                data = SettingsService.get_settings()
                self._send_json({"success": True, "data": data})

            elif path == "/api/backups":
                data = BackupService.list_backups()
                self._send_json({"success": True, "data": data})

            else:
                self._send_json({"error": "Endpoint not found", "path": path}, 404)

        except Exception as e:
            self._send_json({"success": False, "error": str(e)}, 500)

    def do_POST(self):
        url = urllib.parse.urlparse(self.path)
        path = url.path.rstrip("/")
        try:
            body = self._read_json()

            if path == "/api/employees":
                emp_id = EmployeeService.add_employee(body)
                self._send_json({"success": True, "id": emp_id, "message": "Employee added successfully"})

            elif path.startswith("/api/employees/") and path.endswith("/deactivate"):
                emp_id = int(path.split("/")[3])
                EmployeeService.deactivate_employee(emp_id)
                self._send_json({"success": True, "message": "Employee deactivated successfully"})

            elif path == "/api/employees/delete" or path == "/api/employees/deactivate":
                params = urllib.parse.parse_qs(url.query)
                emp_id = int(params.get("id", [0])[0]) or int(body.get("id", 0))
                if emp_id:
                    EmployeeService.delete_employee(emp_id)
                    self._send_json({"success": True, "message": "Employee deactivated successfully"})
                else:
                    self._send_json({"success": False, "error": "Employee id is required"}, 400)

            elif path.startswith("/api/employees/"):
                parts = path.split("/")
                emp_id = int(parts[3])
                ok = EmployeeService.update_employee(emp_id, body)
                if ok:
                    self._send_json({"success": True, "message": "Employee updated successfully"})
                else:
                    self._send_json({"success": False, "error": "Employee not found"}, 404)

            elif path == "/api/attendance/daily":
                t_date = body.get("date")
                rows = body.get("rows", [])
                cnt = AttendanceService.save_daily_sheet(t_date, rows)
                self._send_json({"success": True, "saved_count": cnt, "message": f"Saved {cnt} attendance records."})
                threading.Thread(target=BackupService.auto_backup, args=("AttendanceDaily",), daemon=True).start()

            elif path == "/api/periods":
                p_id = PeriodService.create_period(body)
                self._send_json({"success": True, "id": p_id, "message": "Payroll period created successfully."})
                threading.Thread(target=BackupService.auto_backup, args=("PeriodCreate",), daemon=True).start()

            elif path == "/api/periods/delete" or (path.startswith("/api/periods/") and path.endswith("/delete")):
                params = urllib.parse.parse_qs(url.query)
                p_id = int(params.get("id", [0])[0]) or int(body.get("id", 0)) or (int(path.split("/")[3]) if len(path.split("/")) > 3 else 0)
                if p_id:
                    PeriodService.delete_period(p_id)
                    self._send_json({"success": True, "message": "Payroll period deleted successfully."})
                    threading.Thread(target=BackupService.auto_backup, args=("PeriodDelete",), daemon=True).start()
                else:
                    self._send_json({"success": False, "error": "Period id is required."}, 400)

            elif path == "/api/deductions":
                d_id = DeductionService.add_deduction(body)
                self._send_json({"success": True, "id": d_id, "message": "Deduction saved successfully."})

            elif path == "/api/bonuses":
                b_id = BonusService.add_bonus(body)
                self._send_json({"success": True, "id": b_id, "message": "Bonus saved successfully."})

            elif path == "/api/payroll/approve":
                p_id = int(body.get("period_id"))
                approved_by = body.get("approved_by", "Authorized User")
                res = PayrollService.approve_payroll(p_id, approved_by)
                self._send_json(res)
                if res.get("success"):
                    threading.Thread(target=BackupService.auto_backup, args=("PayrollApprove",), daemon=True).start()

            elif path == "/api/payroll/export_excel":
                p_id = int(body.get("period_id"))
                target_path = body.get("filepath")
                saved = ExcelService.export_payroll_workbook(p_id, target_path)
                self._send_json({"success": True, "saved_path": saved, "message": "Excel workbook generated successfully."})

            elif path == "/api/reports/export_excel":
                report_type = body.get("report_type", "payroll_summary")
                p_id = int(body.get("period_id", 0)) or None
                target_path = body.get("filepath")
                saved = ExcelService.export_report_workbook(report_type, p_id, target_path)
                self._send_json({"success": True, "saved_path": saved, "message": "Excel report exported successfully."})

            elif path == "/api/reports/pdf_payslip":
                emp_id = int(body.get("employee_id"))
                p_id = int(body.get("period_id"))
                target_path = body.get("filepath")
                saved = ReportService.generate_pdf_payslip(emp_id, p_id, target_path)
                self._send_json({"success": True, "saved_path": saved, "message": "Payslip PDF generated successfully."})

            elif path == "/api/settings":
                SettingsService.update_settings(body)
                self._send_json({"success": True, "message": "Settings updated successfully."})

            elif path == "/api/backups/create":
                b_type = body.get("backup_type", "Manual")
                notes = body.get("notes")
                res = BackupService.create_backup(b_type, notes)
                self._send_json(res)

            elif path == "/api/backups/restore":
                source = body.get("source_path")
                res = BackupService.restore_backup(source)
                self._send_json(res)

            elif path == "/api/shutdown":
                self._send_json({"success": True, "message": "Server shutting down."})
                def shutdown_later():
                    import time
                    time.sleep(0.5)
                    os._exit(0)
                import threading
                threading.Thread(target=shutdown_later, daemon=True).start()

            else:
                self._send_json({"error": "Endpoint not found", "path": path}, 404)

        except Exception as e:
            self._send_json({"success": False, "error": str(e)}, 500)

    def do_PUT(self):
        url = urllib.parse.urlparse(self.path)
        path = url.path.rstrip("/")
        try:
            body = self._read_json()
            if path.startswith("/api/employees/"):
                emp_id = int(path.split("/")[3])
                EmployeeService.update_employee(emp_id, body)
                self._send_json({"success": True, "message": "Employee updated successfully"})

            elif path.startswith("/api/periods/"):
                p_id = int(path.split("/")[3])
                PeriodService.update_period(p_id, body)
                self._send_json({"success": True, "message": "Period updated successfully"})

            else:
                self._send_json({"error": "Endpoint not found", "path": path}, 404)
        except Exception as e:
            self._send_json({"success": False, "error": str(e)}, 500)

    def do_DELETE(self):
        url = urllib.parse.urlparse(self.path)
        path = url.path.rstrip("/")
        try:
            if path.startswith("/api/employees/"):
                parts = path.split("/")
                emp_id = int(parts[3])
                EmployeeService.delete_employee(emp_id)
                self._send_json({"success": True, "message": "Employee removed/deactivated successfully"})

            elif path.startswith("/api/periods/"):
                parts = path.split("/")
                p_id = int(parts[3])
                PeriodService.delete_period(p_id)
                self._send_json({"success": True, "message": "Payroll period deleted successfully."})

            elif path.startswith("/api/deductions/"):
                d_id = int(path.split("/")[3])
                DeductionService.delete_deduction(d_id)
                self._send_json({"success": True, "message": "Deduction deleted successfully"})

            elif path.startswith("/api/bonuses/"):
                b_id = int(path.split("/")[3])
                BonusService.delete_bonus(b_id)
                self._send_json({"success": True, "message": "Bonus deleted successfully"})

            else:
                self._send_json({"error": "Endpoint not found", "path": path}, 404)
        except Exception as e:
            self._send_json({"success": False, "error": str(e)}, 500)

    def log_message(self, format, *args):
        # Concise logging
        pass

def _start_auto_backup_worker():
    """Background worker that periodically ensures Documents/PayrollSystem_Backups has an updated copy."""
    import time
    time.sleep(3) # Wait for initial start
    try:
        BackupService.auto_backup("Startup")
    except Exception as e:
        print(f"Startup backup notice: {e}")

    while True:
        try:
            time.sleep(1800) # Every 30 minutes
            BackupService.auto_backup("Periodic")
        except Exception:
            pass

def run_server(port: int = 54321):
    init_database()
    threading.Thread(target=_start_auto_backup_worker, daemon=True).start()
    server_address = ("127.0.0.1", port)
    httpd = ThreadedHTTPServer(server_address, PayrollApiHandler)
    print(f"Payroll Backend API Server running at http://127.0.0.1:{port}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server.")
        httpd.server_close()

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 54321
    run_server(port)
