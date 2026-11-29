using System;
using System.Collections.Generic;
using System.Windows;
using System.Windows.Controls;
using PayrollManagement.Services;
using PayrollManagement.Dialogs;

namespace PayrollManagement.Views
{
    public partial class EmployeesView : UserControl
    {
        private List<Dictionary<string, object>> currentEmployees = new List<Dictionary<string, object>>();
        private bool isLoaded = false;

        public EmployeesView()
        {
            InitializeComponent();
            isLoaded = true;
        }

        public void RefreshData()
        {
            if (GridEmployees == null || TxtRecordCount == null) return;

            string search = TxtSearch != null ? TxtSearch.Text.Trim() : "";
            string status = "Active";
            if (CmbStatusFilter != null && CmbStatusFilter.SelectedItem != null)
            {
                var cbi = CmbStatusFilter.SelectedItem as ComboBoxItem;
                if (cbi != null) status = cbi.Content.ToString();
            }

            string url = string.Format("/api/employees?search={0}&status={1}", Uri.EscapeDataString(search), Uri.EscapeDataString(status));
            var res = ApiClient.Get(url);

            currentEmployees.Clear();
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
                            double sal = 0.0;
                            if (dict.ContainsKey("basic_salary") && dict["basic_salary"] != null)
                            {
                                double.TryParse(dict["basic_salary"].ToString(), out sal);
                            }
                            dict["basic_salary_formatted"] = string.Format("Rs. {0:N2}", sal);
                            currentEmployees.Add(dict);
                        }
                    }
                }
            }

            GridEmployees.ItemsSource = null;
            GridEmployees.ItemsSource = currentEmployees;
            TxtRecordCount.Text = string.Format("Total Employees: {0}", currentEmployees.Count);
        }

        private void TxtSearch_TextChanged(object sender, TextChangedEventArgs e)
        {
            if (!isLoaded) return;
            if (TxtSearchPlaceholder != null)
            {
                TxtSearchPlaceholder.Visibility = string.IsNullOrEmpty(TxtSearch.Text) ? Visibility.Visible : Visibility.Collapsed;
            }
            RefreshData();
        }

        private void CmbStatusFilter_SelectionChanged(object sender, SelectionChangedEventArgs e)
        {
            if (!isLoaded) return;
            RefreshData();
        }

        private void BtnAdd_Click(object sender, RoutedEventArgs e)
        {
            var dlg = new EmployeeDialog();
            dlg.Owner = Window.GetWindow(this);
            if (dlg.ShowDialog() == true)
            {
                RefreshData();
            }
        }

        private void BtnEdit_Click(object sender, RoutedEventArgs e)
        {
            var btn = sender as Button;
            var emp = btn != null ? btn.DataContext as Dictionary<string, object> : null;
            if (emp != null)
            {
                var dlg = new EmployeeDialog(emp);
                dlg.Owner = Window.GetWindow(this);
                if (dlg.ShowDialog() == true)
                {
                    RefreshData();
                }
            }
        }

        private void BtnHistory_Click(object sender, RoutedEventArgs e)
        {
            var btn = sender as Button;
            var emp = btn != null ? btn.DataContext as Dictionary<string, object> : null;
            if (emp != null)
            {
                int empId = Convert.ToInt32(emp["id"]);
                var dlg = new EmployeeHistoryDialog(empId);
                dlg.Owner = Window.GetWindow(this);
                dlg.ShowDialog();
            }
        }

        private void BtnDeactivate_Click(object sender, RoutedEventArgs e)
        {
            var btn = sender as Button;
            var emp = btn != null ? btn.DataContext as Dictionary<string, object> : null;
            if (emp != null)
            {
                int empId = Convert.ToInt32(emp["id"]);
                string name = emp.ContainsKey("full_name") ? emp["full_name"].ToString() : "Employee";

                var confirm = MessageBox.Show(
                    string.Format("Are you sure you want to deactivate {0}?\nHistorical payroll and attendance records will be preserved safely.", name),
                    "Confirm Deactivation",
                    MessageBoxButton.YesNo,
                    MessageBoxImage.Question
                );

                if (confirm == MessageBoxResult.Yes)
                {
                    var res = ApiClient.Post(string.Format("/api/employees/delete?id={0}", empId), new Dictionary<string, object>());
                    if (res != null && res.ContainsKey("success") && Convert.ToBoolean(res["success"]))
                    {
                        RefreshData();
                    }
                    else
                    {
                        string errMsg = (res != null && res.ContainsKey("error") && res["error"] != null) ? res["error"].ToString() :
                                        (res != null && res.ContainsKey("message") && res["message"] != null) ? res["message"].ToString() :
                                        "Failed to deactivate employee.";
                        MessageBox.Show(errMsg, "Error", MessageBoxButton.OK, MessageBoxImage.Error);
                    }
                }
            }
        }
    }
}
