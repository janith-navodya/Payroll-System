using System;
using System.Windows;
using System.Windows.Controls;
using PayrollManagement.Services;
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
        private string currentViewName = "";

        public MainWindow()
        {
            InitializeComponent();
            UpdateThemeButtonUI();
            NavigateTo("Dashboard");
        }

        private void UpdateThemeButtonUI()
        {
            if (TxtThemeIcon != null && TxtThemeLabel != null)
            {
                if (ThemeManager.IsDarkMode)
                {
                    TxtThemeIcon.Text = "🌙";
                    TxtThemeLabel.Text = "Dark Mode";
                }
                else
                {
                    TxtThemeIcon.Text = "☀️";
                    TxtThemeLabel.Text = "Light Mode";
                }
            }
        }

        private void BtnToggleTheme_Click(object sender, RoutedEventArgs e)
        {
            ThemeManager.ToggleTheme();
            UpdateThemeButtonUI();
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
            if (string.IsNullOrEmpty(viewName)) return;

            try
            {
                switch (viewName)
                {
                    case "Dashboard":
                        TxtHeaderTitle.Text = "Dashboard Overview";
                        if (dashboardView == null) dashboardView = new DashboardView(this);
                        dashboardView.RefreshData();
                        MainContentFrame.Content = dashboardView;
                        NavDashboard.IsChecked = true;
                        currentViewName = "Dashboard";
                        break;

                    case "Employees":
                        TxtHeaderTitle.Text = "Employee Management";
                        if (employeesView == null) employeesView = new EmployeesView();
                        employeesView.RefreshData();
                        MainContentFrame.Content = employeesView;
                        NavEmployees.IsChecked = true;
                        currentViewName = "Employees";
                        break;

                    case "Attendance":
                        TxtHeaderTitle.Text = "Attendance Management";
                        if (attendanceView == null) attendanceView = new AttendanceView();
                        attendanceView.RefreshData();
                        MainContentFrame.Content = attendanceView;
                        NavAttendance.IsChecked = true;
                        currentViewName = "Attendance";
                        break;

                    case "Payroll":
                        TxtHeaderTitle.Text = "Payroll Processing";
                        if (payrollView == null) payrollView = new PayrollView();
                        payrollView.RefreshData();
                        MainContentFrame.Content = payrollView;
                        NavPayroll.IsChecked = true;
                        currentViewName = "Payroll";
                        break;

                    case "Reports":
                        TxtHeaderTitle.Text = "Payroll & Statutory Reports";
                        if (reportsView == null) reportsView = new ReportsView();
                        reportsView.RefreshData();
                        MainContentFrame.Content = reportsView;
                        NavReports.IsChecked = true;
                        currentViewName = "Reports";
                        break;

                    case "Settings":
                        TxtHeaderTitle.Text = "System & Statutory Settings";
                        if (settingsView == null) settingsView = new SettingsView();
                        settingsView.RefreshData();
                        MainContentFrame.Content = settingsView;
                        NavSettings.IsChecked = true;
                        currentViewName = "Settings";
                        break;
                }
            }
            catch (Exception ex)
            {
                MessageBox.Show(
                    "Error loading view '" + viewName + "': " + ex.Message,
                    "Navigation Notice",
                    MessageBoxButton.OK,
                    MessageBoxImage.Warning
                );
            }
        }
    }
}
