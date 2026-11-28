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
                    if (TxtReportTitle != null)
                    {
                        TxtReportTitle.Text = data.ContainsKey("title") ? data["title"].ToString() : "Report Results";
                    }

                    if (data.ContainsKey("rows"))
                    {
                        var rows = data["rows"] as System.Collections.ArrayList;
                        DataTable dt = new DataTable();
                        if (rows != null && rows.Count > 0)
                        {
                            var first = rows[0] as Dictionary<string, object>;
                            if (first != null)
                            {
                                foreach (var key in first.Keys)
                                {
                                    dt.Columns.Add(key);
                                }
                                foreach (var item in rows)
                                {
                                    var r = item as Dictionary<string, object>;
                                    if (r != null)
                                    {
                                        var dr = dt.NewRow();
                                        foreach (var key in first.Keys)
                                        {
                                            dr[key] = r.ContainsKey(key) && r[key] != null ? r[key].ToString() : "";
                                        }
                                        dt.Rows.Add(dr);
                                    }
                                }
                            }
                        }
                        GridReport.ItemsSource = null;
                        GridReport.ItemsSource = dt.DefaultView;
                    }
                }
            }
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

            var sfd = new SaveFileDialog();
            sfd.Filter = "Excel Workbook (*.xlsx)|*.xlsx";
            sfd.FileName = string.Format("Payroll_Report_{0}.xlsx", currentPeriodId);

            if (sfd.ShowDialog() == true)
            {
                var payload = new Dictionary<string, object>();
                payload["period_id"] = currentPeriodId;
                payload["filepath"] = sfd.FileName;

                var res = ApiClient.Post("/api/payroll/export_excel", payload);
                if (res != null && res.ContainsKey("success") && Convert.ToBoolean(res["success"]))
                {
                    var open = MessageBox.Show("Excel workbook created successfully!\nWould you like to open it now?", "Export Success", MessageBoxButton.YesNo, MessageBoxImage.Information);
                    if (open == MessageBoxResult.Yes)
                    {
                        System.Diagnostics.Process.Start(sfd.FileName);
                    }
                }
                else
                {
                    MessageBox.Show("Failed to export Excel report.", "Error", MessageBoxButton.OK, MessageBoxImage.Error);
                }
            }
        }
    }
}
