using System;
using System.Collections.Generic;
using System.Data;
using System.Windows;
using System.Windows.Controls;
using Microsoft.Win32;
using PayrollManagement.Services;

namespace PayrollManagement.Views
{
    public partial class ReportsView : UserControl
    {
        private List<Dictionary<string, object>> periodList = new List<Dictionary<string, object>>();
        private List<Dictionary<string, object>> employeeList = new List<Dictionary<string, object>>();
        private int currentPeriodId = 0;
        private bool isLoaded = false;

        private static readonly Dictionary<string, string> ColumnHeaderMap = new Dictionary<string, string>
        {
            { "employee_number", "Emp ID" },
            { "employee_name", "Employee Name" },
            { "designation", "Designation" },
            { "basic_salary", "Basic Salary" },
            { "daily_rate", "Daily Rate" },
            { "hourly_rate", "Hourly Rate" },
            { "minute_rate", "Late Rate/Min" },
            { "working_days_divisor", "Working Days" },
            { "shift_hours", "Shift Hours" },
            { "present_days", "Present" },
            { "absent_days", "Absent" },
            { "late_minutes", "Late (mins)" },
            { "late_deduction", "Late Ded." },
            { "ot_hours", "OT Hours" },
            { "ot_rate", "OT Rate/Hr" },
            { "ot_amount", "OT Amount" },
            { "attendance_bonus", "Att. Bonus" },
            { "other_bonuses", "Other Bonus" },
            { "allowances", "Allowances" },
            { "gross_earnings", "Gross Earnings" },
            { "advance_deduction", "Advance" },
            { "loan_deduction", "Loan" },
            { "other_deductions", "Other Ded." },
            { "epf_base", "EPF Base" },
            { "employee_epf", "Emp. EPF (8%)" },
            { "total_deductions", "Total Deductions" },
            { "net_salary", "Net Salary" },
            { "employer_epf", "Empr. EPF (12%)" },
            { "employer_etf", "Empr. ETF (3%)" },
            { "total_epf", "Total EPF (20%)" },
            { "total_contributions", "Total EPF/ETF (23%)" },
            { "attendance_date", "Date" },
            { "in_time", "In Time" },
            { "out_time", "Out Time" },
            { "working_hours", "Working Hours" },
            { "total_days_recorded", "Days Recorded" },
            { "total_late_minutes", "Total Late (mins)" },
            { "total_ot_hours", "Total OT Hours" },
            { "total_working_hours", "Total Work Hours" },
            { "amount", "Amount" },
            { "balance", "Remaining Balance" },
            { "category_name", "Category" },
            { "category", "Category" },
            { "description", "Description" },
            { "deduction_date", "Date" },
            { "effective_date", "Date" },
            { "bonus_date", "Date" },
            { "period_name", "Payroll Period" }
        };

        private static readonly HashSet<string> HiddenColumns = new HashSet<string>
        {
            "id", "employee_id", "period_id", "created_at", "updated_at", "is_active", "is_locked",
            "notes", "approved_by", "approved_at", "shift_start", "shift_end", "has_run", "employee_epf_rate",
            "employer_epf_rate", "employer_etf_rate"
        };

        private static readonly HashSet<string> CurrencyColumns = new HashSet<string>
        {
            "basic_salary", "daily_rate", "hourly_rate", "minute_rate", "late_deduction",
            "ot_rate", "ot_amount", "attendance_bonus", "other_bonuses", "allowances",
            "gross_earnings", "advance_deduction", "loan_deduction", "other_deductions",
            "epf_base", "employee_epf", "total_deductions", "net_salary", "employer_epf",
            "employer_etf", "total_epf", "total_contributions", "amount", "balance"
        };

        private static readonly HashSet<string> HoursColumns = new HashSet<string>
        {
            "ot_hours", "working_hours", "shift_hours", "total_ot_hours", "total_working_hours"
        };

        private static readonly HashSet<string> IntegerColumns = new HashSet<string>
        {
            "working_days_divisor", "present_days", "absent_days", "late_minutes",
            "total_days_recorded", "total_late_minutes"
        };

        public ReportsView()
        {
            InitializeComponent();
            isLoaded = true;
        }

        public void RefreshData()
        {
            if (CmbReportPeriod == null || CmbReportEmployee == null || GridReport == null) return;
            LoadPeriods();
            LoadEmployees();
            LoadActiveReport();
        }

        private void LoadPeriods()
        {
            if (CmbReportPeriod == null) return;
            var res = ApiClient.Get("/api/periods");
            periodList.Clear();
            CmbReportPeriod.Items.Clear();

            if (res != null && res.ContainsKey("data"))
            {
                var list = res["data"] as System.Collections.ArrayList;
                if (list != null)
                {
                    foreach (var item in list)
                    {
                        var dict = item as Dictionary<string, object>;
                        if (dict != null)
                        {
                            periodList.Add(dict);
                            string pName = dict.ContainsKey("period_name") && dict["period_name"] != null ? dict["period_name"].ToString() : "Period";
                            CmbReportPeriod.Items.Add(string.Format("{0} ({1} to {2})", pName, dict["start_date"], dict["end_date"]));
                        }
                    }
                }
            }

            if (CmbReportPeriod.Items.Count > 0)
            {
                CmbReportPeriod.SelectedIndex = 0;
            }
        }

        private void LoadEmployees()
        {
            if (CmbReportEmployee == null) return;
            var res = ApiClient.Get("/api/employees?status=Active");
            employeeList.Clear();
            CmbReportEmployee.Items.Clear();

            if (res != null && res.ContainsKey("data"))
            {
                var list = res["data"] as System.Collections.ArrayList;
                if (list != null)
                {
                    foreach (var item in list)
                    {
                        var dict = item as Dictionary<string, object>;
                        if (dict != null)
                        {
                            employeeList.Add(dict);
                            CmbReportEmployee.Items.Add(string.Format("{0} - {1}", dict["employee_number"], dict["full_name"]));
                        }
                    }
                }
            }

            if (CmbReportEmployee.Items.Count > 0)
            {
                CmbReportEmployee.SelectedIndex = 0;
            }
        }

        private void CmbReportType_SelectionChanged(object sender, SelectionChangedEventArgs e)
        {
            if (!isLoaded || PnlPeriodChooser == null || PnlEmployeeChooser == null || CmbReportType == null || CmbReportType.SelectedItem == null) return;
            string selected = ((ComboBoxItem)CmbReportType.SelectedItem).Content.ToString();

            if (selected.Contains("Payslip"))
            {
                PnlPeriodChooser.Visibility = Visibility.Visible;
                PnlEmployeeChooser.Visibility = Visibility.Visible;
                BtnExportPdf.Visibility = Visibility.Visible;
            }
            else
            {
                PnlPeriodChooser.Visibility = Visibility.Visible;
                PnlEmployeeChooser.Visibility = Visibility.Collapsed;
                BtnExportPdf.Visibility = Visibility.Collapsed;
            }
            LoadActiveReport();
        }

        private void CmbReportPeriod_SelectionChanged(object sender, SelectionChangedEventArgs e)
        {
            if (!isLoaded || CmbReportPeriod == null) return;
            LoadActiveReport();
        }

        private void BtnViewReport_Click(object sender, RoutedEventArgs e)
        {
            LoadActiveReport();
        }

        private void LoadActiveReport()
        {
            if (CmbReportType == null || CmbReportType.SelectedItem == null || GridReport == null) return;

            string selected = ((ComboBoxItem)CmbReportType.SelectedItem).Content.ToString();
            string repType = "payroll_summary";

            if (selected.Contains("EPF/ETF")) repType = "epf_etf_summary";
            else if (selected.Contains("Attendance Summary")) repType = "attendance_summary";
            else if (selected.Contains("Late")) repType = "late_report";
            else if (selected.Contains("Overtime")) repType = "ot_report";
            else if (selected.Contains("Advances")) repType = "deductions_report";
            else if (selected.Contains("Bonuses")) repType = "bonuses_report";
            else if (selected.Contains("Payslip")) repType = "payroll_summary";

            int pId = 0;
            if (CmbReportPeriod != null && CmbReportPeriod.SelectedIndex >= 0 && CmbReportPeriod.SelectedIndex < periodList.Count)
            {
                pId = Convert.ToInt32(periodList[CmbReportPeriod.SelectedIndex]["id"]);
                currentPeriodId = pId;
            }

            var res = ApiClient.Get(string.Format("/api/reports?type={0}&period_id={1}", repType, pId));
            if (res != null && res.ContainsKey("data"))
            {
                var data = res["data"] as Dictionary<string, object>;
                if (data != null)
                {
                    string title = data.ContainsKey("title") && data["title"] != null ? data["title"].ToString() : "Report Results";
                    if (TxtReportTitle != null)
                    {
                        TxtReportTitle.Text = title;
                    }

                    DataTable dt = new DataTable();
                    if (data.ContainsKey("rows"))
                    {
                        var rows = data["rows"] as System.Collections.ArrayList;
                        if (rows != null && rows.Count > 0)
                        {
                            var first = rows[0] as Dictionary<string, object>;
                            if (first != null)
                            {
                                var validCols = new List<string>();
                                foreach (var key in first.Keys)
                                {
                                    if (!HiddenColumns.Contains(key))
                                    {
                                        validCols.Add(key);
                                        string header = ColumnHeaderMap.ContainsKey(key) ? ColumnHeaderMap[key] : key;
                                        dt.Columns.Add(header, typeof(string));
                                    }
                                }

                                foreach (var item in rows)
                                {
                                    var r = item as Dictionary<string, object>;
                                    if (r != null)
                                    {
                                        var dr = dt.NewRow();
                                        foreach (var key in validCols)
                                        {
                                            string header = ColumnHeaderMap.ContainsKey(key) ? ColumnHeaderMap[key] : key;
                                            dr[header] = FormatValue(key, r.ContainsKey(key) ? r[key] : null);
                                        }
                                        dt.Rows.Add(dr);
                                    }
                                }
                            }
                        }
                        else
                        {
                            if (TxtReportTitle != null)
                            {
                                TxtReportTitle.Text = title + "  —  (No records found for this period)";
                            }
                        }
                    }
                    GridReport.ItemsSource = null;
                    GridReport.ItemsSource = dt.DefaultView;
                }
            }
        }

        private string FormatValue(string key, object val)
        {
            if (val == null || val == DBNull.Value) return "-";
            string s = val.ToString().Trim();
            if (string.IsNullOrEmpty(s)) return "-";

            if (CurrencyColumns.Contains(key))
            {
                double d;
                if (double.TryParse(s, out d))
                {
                    return string.Format("Rs. {0:N2}", d);
                }
            }
            else if (HoursColumns.Contains(key))
            {
                double d;
                if (double.TryParse(s, out d))
                {
                    return string.Format("{0:N2} hrs", d);
                }
            }
            else if (IntegerColumns.Contains(key))
            {
                int i;
                if (int.TryParse(s, out i))
                {
                    return i.ToString();
                }
            }

            return s;
        }

        private void GridReport_AutoGeneratingColumn(object sender, DataGridAutoGeneratingColumnEventArgs e)
        {
            string header = e.PropertyName;
            var textCol = e.Column as DataGridTextColumn;
            if (textCol == null) return;

            var style = new Style(typeof(TextBlock));

            // Alignments
            if (header.Contains("Rs.") || header.Contains("Salary") || header.Contains("Rate") ||
                header.Contains("Earnings") || header.Contains("Ded") || header.Contains("Bonus") ||
                header.Contains("EPF") || header.Contains("ETF") || header.Contains("Net") ||
                header.Contains("Hours") || header.Contains("Days") || header.Contains("Late") ||
                header.Contains("Amount") || header.Contains("Balance"))
            {
                style.Setters.Add(new Setter(TextBlock.TextAlignmentProperty, TextAlignment.Right));
                style.Setters.Add(new Setter(TextBlock.PaddingProperty, new Thickness(0, 0, 14, 0)));
                textCol.MinWidth = 100;
            }
            else if (header.Contains("ID") || header.Contains("Date") || header.Contains("Time") || header.Contains("Status"))
            {
                style.Setters.Add(new Setter(TextBlock.TextAlignmentProperty, TextAlignment.Center));
                style.Setters.Add(new Setter(TextBlock.PaddingProperty, new Thickness(6, 0, 6, 0)));
                textCol.MinWidth = 90;
            }
            else
            {
                style.Setters.Add(new Setter(TextBlock.TextAlignmentProperty, TextAlignment.Left));
                style.Setters.Add(new Setter(TextBlock.PaddingProperty, new Thickness(14, 0, 10, 0)));
                textCol.MinWidth = 130;
            }

            textCol.ElementStyle = style;
        }

        private void BtnExportPdf_Click(object sender, RoutedEventArgs e)
        {
            if (currentPeriodId <= 0 || CmbReportEmployee.SelectedIndex < 0 || CmbReportEmployee.SelectedIndex >= employeeList.Count)
            {
                MessageBox.Show("Please select an employee and period to generate payslip.", "Info", MessageBoxButton.OK, MessageBoxImage.Information);
                return;
            }

            var emp = employeeList[CmbReportEmployee.SelectedIndex];
            int empId = Convert.ToInt32(emp["id"]);

            var sfd = new SaveFileDialog();
            sfd.Filter = "PDF Document (*.pdf)|*.pdf";
            sfd.FileName = string.Format("Payslip_{0}_Period_{1}.pdf", emp["employee_number"], currentPeriodId);

            if (sfd.ShowDialog() == true)
            {
                var payload = new Dictionary<string, object>();
                payload["employee_id"] = empId;
                payload["period_id"] = currentPeriodId;
                payload["filepath"] = sfd.FileName;

                var res = ApiClient.Post("/api/reports/pdf_payslip", payload);
                if (res != null && res.ContainsKey("success") && Convert.ToBoolean(res["success"]))
                {
                    var open = MessageBox.Show("Payslip PDF generated successfully!\nWould you like to open it now?", "Export Success", MessageBoxButton.YesNo, MessageBoxImage.Information);
                    if (open == MessageBoxResult.Yes)
                    {
                        System.Diagnostics.Process.Start(sfd.FileName);
                    }
                }
                else
                {
                    MessageBox.Show("Failed to generate PDF payslip.", "Error", MessageBoxButton.OK, MessageBoxImage.Error);
                }
            }
        }

        private void BtnExportExcel_Click(object sender, RoutedEventArgs e)
        {
            if (currentPeriodId <= 0)
            {
                MessageBox.Show("Please select a payroll period.", "Info", MessageBoxButton.OK, MessageBoxImage.Information);
                return;
            }

            string selected = CmbReportType != null && CmbReportType.SelectedItem != null 
                ? ((ComboBoxItem)CmbReportType.SelectedItem).Content.ToString() 
                : "Payroll Summary";

            string repType = "payroll_summary";
            string filePrefix = "Payroll_Summary";

            if (selected.Contains("EPF/ETF")) { repType = "epf_etf_summary"; filePrefix = "EPF_ETF_Remittance"; }
            else if (selected.Contains("Attendance Summary")) { repType = "attendance_summary"; filePrefix = "Attendance_Summary"; }
            else if (selected.Contains("Late")) { repType = "late_report"; filePrefix = "Late_Attendance_Report"; }
            else if (selected.Contains("Overtime")) { repType = "ot_report"; filePrefix = "Overtime_Hours_Report"; }
            else if (selected.Contains("Advances")) { repType = "deductions_report"; filePrefix = "Advances_Loans_Report"; }
            else if (selected.Contains("Bonuses")) { repType = "bonuses_report"; filePrefix = "Bonuses_Allowances_Report"; }
            else if (selected.Contains("Payslip")) { repType = "payroll_summary"; filePrefix = "Employee_Payslip"; }

            string pName = currentPeriodId.ToString();
            if (CmbReportPeriod != null && CmbReportPeriod.SelectedIndex >= 0 && CmbReportPeriod.SelectedIndex < periodList.Count)
            {
                var p = periodList[CmbReportPeriod.SelectedIndex];
                if (p.ContainsKey("period_name") && p["period_name"] != null)
                {
                    pName = p["period_name"].ToString().Replace(" ", "_").Replace("/", "-");
                }
            }

            var sfd = new SaveFileDialog();
            sfd.Filter = "Excel Workbook (*.xlsx)|*.xlsx";
            sfd.FileName = string.Format("{0}_{1}.xlsx", filePrefix, pName);

            if (sfd.ShowDialog() == true)
            {
                var payload = new Dictionary<string, object>();
                payload["report_type"] = repType;
                payload["period_id"] = currentPeriodId;
                payload["filepath"] = sfd.FileName;

                var res = ApiClient.Post("/api/reports/export_excel", payload);
                if (res != null && res.ContainsKey("success") && Convert.ToBoolean(res["success"]))
                {
                    var open = MessageBox.Show(string.Format("{0} exported to Excel successfully!\nWould you like to open it now?", selected), "Export Success", MessageBoxButton.YesNo, MessageBoxImage.Information);
                    if (open == MessageBoxResult.Yes)
                    {
                        System.Diagnostics.Process.Start(sfd.FileName);
                    }
                }
                else
                {
                    string errMsg = res != null && res.ContainsKey("error") ? res["error"].ToString() : "Failed to export Excel report.";
                    MessageBox.Show(errMsg, "Error", MessageBoxButton.OK, MessageBoxImage.Error);
                }
            }
        }
    }
}
