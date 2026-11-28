using System;
using System.Collections.Generic;
using System.Windows;
using System.Windows.Controls;
using PayrollManagement.Services;
using PayrollManagement.Dialogs;

namespace PayrollManagement.Views
{
    public partial class DashboardView : UserControl
    {
        private MainWindow mainWindow;

        public DashboardView() : this(null)
        {
        }

        public DashboardView(MainWindow main)
        {
            InitializeComponent();
            this.mainWindow = main;
        }

        public void RefreshData()
        {
            if (TxtActiveEmployees == null || TxtTodayAttendance == null) return;
            var res = ApiClient.Get("/api/dashboard");
            if (res != null && res.ContainsKey("data"))
            {
                var data = res["data"] as Dictionary<string, object>;
                if (data != null)
                {
                    TxtActiveEmployees.Text = (data.ContainsKey("active_employees") ? data["active_employees"].ToString() : "0");
                    TxtTodayAttendance.Text = (data.ContainsKey("today_attendance") ? data["today_attendance"].ToString() : "0");
                    
                    if (data.ContainsKey("today_date") && data["today_date"] != null)
                    {
                        TxtTodayDate.Text = "Date: " + data["today_date"].ToString();
                    }

                    if (data.ContainsKey("current_period") && data["current_period"] != null)
                    {
                        var p = data["current_period"] as Dictionary<string, object>;
                        if (p != null)
                        {
                            TxtCurrentPeriod.Text = (p.ContainsKey("period_name") && p["period_name"] != null ? p["period_name"].ToString() : "Draft Period");
                            TxtPeriodStatus.Text = "Status: " + (p.ContainsKey("status") ? p["status"].ToString() : "Draft");
                        }
                    }
                    else
                    {
                        TxtCurrentPeriod.Text = "None Set";
                        TxtPeriodStatus.Text = "Create period in Payroll";
                    }

                    if (data.ContainsKey("last_payroll_run") && data["last_payroll_run"] != null)
                    {
                        var lastRun = data["last_payroll_run"] as Dictionary<string, object>;
                        if (lastRun != null)
                        {
                            double net = 0.0;
                            if (lastRun.ContainsKey("total_net") && lastRun["total_net"] != null)
                            {
                                double.TryParse(lastRun["total_net"].ToString(), out net);
                            }
                            TxtLastPayroll.Text = string.Format("Rs. {0:N2}", net);
                            string pName = lastRun.ContainsKey("period_name") && lastRun["period_name"] != null ? lastRun["period_name"].ToString() : "Finalized";
                            TxtLastPayrollPeriod.Text = "Period: " + pName;
                        }
                    }
                    else
                    {
                        TxtLastPayroll.Text = "Rs. 0.00";
                        TxtLastPayrollPeriod.Text = "No finalized runs yet";
                    }
                }
            }
        }

        private void BtnAddEmployee_Click(object sender, RoutedEventArgs e)
        {
            var dlg = new EmployeeDialog();
            dlg.Owner = Window.GetWindow(this);
            if (dlg.ShowDialog() == true)
            {
                RefreshData();
                mainWindow.NavigateTo("Employees");
            }
        }

        private void BtnAttendance_Click(object sender, RoutedEventArgs e)
        {
            mainWindow.NavigateTo("Attendance");
        }

        private void BtnPayroll_Click(object sender, RoutedEventArgs e)
        {
            mainWindow.NavigateTo("Payroll");
        }

        private void BtnReports_Click(object sender, RoutedEventArgs e)
        {
            mainWindow.NavigateTo("Reports");
        }
    }
}
