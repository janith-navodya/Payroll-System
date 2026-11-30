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

        private ScrollViewer scrollViewerEmployees = null;
        private ScrollViewer scrollViewerActions = null;
        private bool isSyncingScroll = false;
        private bool isSyncingSelection = false;

        public EmployeesView()
        {
            InitializeComponent();
            isLoaded = true;
            Loaded += (s, e) => Dispatcher.BeginInvoke(new Action(EnsureScrollViewers), System.Windows.Threading.DispatcherPriority.Loaded);
        }

        private ScrollViewer GetScrollViewer(DependencyObject dep)
        {
            if (dep == null) return null;
            for (int i = 0; i < System.Windows.Media.VisualTreeHelper.GetChildrenCount(dep); i++)
            {
                var child = System.Windows.Media.VisualTreeHelper.GetChild(dep, i);
                var sv = child as ScrollViewer;
                if (sv != null) return sv;
                var sub = GetScrollViewer(child);
                if (sub != null) return sub;
            }
            return null;
        }

        private void EnsureScrollViewers()
        {
            if (scrollViewerEmployees == null && GridEmployees != null)
            {
                scrollViewerEmployees = GetScrollViewer(GridEmployees);
                if (scrollViewerEmployees != null)
                {
                    scrollViewerEmployees.ScrollChanged += (s, e) =>
                    {
                        if (isSyncingScroll) return;
                        isSyncingScroll = true;
                        if (scrollViewerActions != null && e.VerticalChange != 0)
                        {
                            scrollViewerActions.ScrollToVerticalOffset(e.VerticalOffset);
                        }
                        isSyncingScroll = false;
                    };
                }
            }

            if (scrollViewerActions == null && GridActions != null)
            {
                scrollViewerActions = GetScrollViewer(GridActions);
                if (scrollViewerActions != null)
                {
                    scrollViewerActions.ScrollChanged += (s, e) =>
                    {
                        if (isSyncingScroll) return;
                        isSyncingScroll = true;
                        if (scrollViewerEmployees != null && e.VerticalChange != 0)
                        {
                            scrollViewerEmployees.ScrollToVerticalOffset(e.VerticalOffset);
                        }
                        isSyncingScroll = false;
                    };
                }
            }
        }

        private void Grid_PreviewMouseWheel(object sender, System.Windows.Input.MouseWheelEventArgs e)
        {
            EnsureScrollViewers();
            if (scrollViewerActions != null && e.Delta != 0)
            {
                double newOffset = scrollViewerActions.VerticalOffset - (e.Delta / 3.0);
                if (newOffset < 0) newOffset = 0;
                if (newOffset > scrollViewerActions.ScrollableHeight) newOffset = scrollViewerActions.ScrollableHeight;

                isSyncingScroll = true;
                scrollViewerActions.ScrollToVerticalOffset(newOffset);
                if (scrollViewerEmployees != null)
                {
                    scrollViewerEmployees.ScrollToVerticalOffset(newOffset);
                }
                isSyncingScroll = false;
                e.Handled = true;
            }
        }

        private void GridEmployees_SelectionChanged(object sender, SelectionChangedEventArgs e)
        {
            if (isSyncingSelection || GridActions == null) return;
            isSyncingSelection = true;
            GridActions.SelectedIndex = GridEmployees.SelectedIndex;
            isSyncingSelection = false;
        }

        private void GridActions_SelectionChanged(object sender, SelectionChangedEventArgs e)
        {
            if (isSyncingSelection || GridEmployees == null) return;
            isSyncingSelection = true;
            GridEmployees.SelectedIndex = GridActions.SelectedIndex;
            isSyncingSelection = false;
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

            if (GridActions != null)
            {
                GridActions.ItemsSource = null;
                GridActions.ItemsSource = currentEmployees;
            }

            Dispatcher.BeginInvoke(new Action(EnsureScrollViewers), System.Windows.Threading.DispatcherPriority.Background);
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
