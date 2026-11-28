using System;
using System.Windows;
using System.Windows.Controls;
using PayrollManagement.Views;

namespace PayrollManagement
{
    public partial class MainWindow : Window
    {
        private DashboardView dashboardView;
        private EmployeesView employeesView;
        private AttendanceView attendanceView;
        private PayrollView payrollView;
        private ReportsView reportsView;
        private SettingsView settingsView;

        public MainWindow()
        {
            InitializeComponent();
            NavigateTo("Dashboard");
        }

        private void Nav_Click(object sender, RoutedEventArgs e)
        {
            var rb = sender as RadioButton;
            if (rb != null && rb.Tag != null)
            {
                NavigateTo(rb.Tag.ToString());
            }
        }

        public void NavigateTo(string viewName)
        {
            switch (viewName)
            {
                case "Dashboard":
                    TxtHeaderTitle.Text = "Dashboard Overview";
                    if (dashboardView == null) dashboardView = new DashboardView(this);
                    dashboardView.RefreshData();
                    MainContentFrame.Content = dashboardView;
                    NavDashboard.IsChecked = true;
                    break;

                case "Employees":
                    TxtHeaderTitle.Text = "Employee Management";
                    if (employeesView == null) employeesView = new EmployeesView();
                    employeesView.RefreshData();
                    MainContentFrame.Content = employeesView;
                    NavEmployees.IsChecked = true;
                    break;

                case "Attendance":
                    TxtHeaderTitle.Text = "Attendance Management";
                    if (attendanceView == null) attendanceView = new AttendanceView();
                    attendanceView.RefreshData();
                    MainContentFrame.Content = attendanceView;
                    NavAttendance.IsChecked = true;
                    break;

                case "Payroll":
                    TxtHeaderTitle.Text = "Payroll Processing";
                    if (payrollView == null) payrollView = new PayrollView();
                    payrollView.RefreshData();
                    MainContentFrame.Content = payrollView;
                    NavPayroll.IsChecked = true;
                    break;

                case "Reports":
                    TxtHeaderTitle.Text = "Payroll & Statutory Reports";
                    if (reportsView == null) reportsView = new ReportsView();
                    reportsView.RefreshData();
                    MainContentFrame.Content = reportsView;
                    NavReports.IsChecked = true;
                    break;

                case "Settings":
                    TxtHeaderTitle.Text = "System & Statutory Settings";
                    if (settingsView == null) settingsView = new SettingsView();
                    settingsView.RefreshData();
                    MainContentFrame.Content = settingsView;
                    NavSettings.IsChecked = true;
                    break;
            }
        }
    }
}
