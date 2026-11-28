using System;
using System.Collections.Generic;
using System.Windows;
using System.Windows.Controls;
using PayrollManagement.Services;

namespace PayrollManagement.Dialogs
{
    public partial class DeductionDialog : Window
    {
        private int periodId;
        private List<Dictionary<string, object>> employeeList = new List<Dictionary<string, object>>();

        public DeductionDialog(int pId)
        {
            InitializeComponent();
            this.periodId = pId;
            LoadEmployees();
        }

        private void LoadEmployees()
        {
            var res = ApiClient.Get("/api/employees?status=Active");
            employeeList.Clear();
            CmbEmployees.Items.Clear();

            if (res != null && res.ContainsKey("data"))
            {
                var list = res["data"] as System.Collections.ArrayList;
                if (list != null)
                {
                    foreach (var item in list)
                    {
                        var emp = item as Dictionary<string, object>;
                        if (emp != null)
                        {
                            employeeList.Add(emp);
                            CmbEmployees.Items.Add(string.Format("{0} - {1}", emp["employee_number"], emp["full_name"]));
                        }
                    }
                }
            }

            if (CmbEmployees.Items.Count > 0)
            {
                CmbEmployees.SelectedIndex = 0;
            }
        }

        private void CmbCategory_SelectionChanged(object sender, SelectionChangedEventArgs e)
        {
            if (PnlTotalLoan == null) return;
            string cat = ((ComboBoxItem)CmbCategory.SelectedItem).Content.ToString();
            PnlTotalLoan.Visibility = cat.Contains("Loan") ? Visibility.Visible : Visibility.Collapsed;
        }

        private void BtnSave_Click(object sender, RoutedEventArgs e)
        {
            if (CmbEmployees.SelectedIndex < 0 || CmbEmployees.SelectedIndex >= employeeList.Count)
            {
                MessageBox.Show("Please select an employee.", "Validation Error", MessageBoxButton.OK, MessageBoxImage.Warning);
                return;
            }

            double amount = 0.0;
            if (!double.TryParse(TxtAmount.Text.Trim(), out amount) || amount <= 0)
            {
                MessageBox.Show("Please enter a valid positive deduction amount.", "Validation Error", MessageBoxButton.OK, MessageBoxImage.Warning);
                TxtAmount.Focus();
                return;
            }

            var emp = employeeList[CmbEmployees.SelectedIndex];
            string category = ((ComboBoxItem)CmbCategory.SelectedItem).Content.ToString();
            double totalLoan = 0.0;
            if (category.Contains("Loan"))
            {
                double.TryParse(TxtTotalLoan.Text.Trim(), out totalLoan);
                if (totalLoan <= 0) totalLoan = amount;
            }

            var payload = new Dictionary<string, object>();
            payload["employee_id"] = Convert.ToInt32(emp["id"]);
            payload["period_id"] = periodId;
            payload["category"] = category;
            payload["amount"] = amount;
            payload["total_loan_amount"] = totalLoan;
            payload["description"] = TxtDescription.Text.Trim();

            var res = ApiClient.Post("/api/deductions", payload);
            if (res != null && res.ContainsKey("success") && Convert.ToBoolean(res["success"]))
            {
                DialogResult = true;
                Close();
            }
            else
            {
                string msg = res != null && res.ContainsKey("error") ? res["error"].ToString() : "Failed to add deduction.";
                MessageBox.Show(msg, "Error", MessageBoxButton.OK, MessageBoxImage.Error);
            }
        }

        private void BtnCancel_Click(object sender, RoutedEventArgs e)
        {
            DialogResult = false;
            Close();
        }
    }
}
