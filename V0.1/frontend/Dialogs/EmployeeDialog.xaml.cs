using System;
using System.Collections.Generic;
using System.Windows;
using System.Windows.Controls;
using PayrollManagement.Services;

namespace PayrollManagement.Dialogs
{
    public partial class EmployeeDialog : Window
    {
        private int employeeId = 0;
        private bool isEditMode = false;

        public EmployeeDialog()
        {
            InitializeComponent();
            DpDateJoined.SelectedDate = DateTime.Today;
        }

        public EmployeeDialog(Dictionary<string, object> emp) : this()
        {
            isEditMode = true;
            employeeId = Convert.ToInt32(emp["id"]);
            TxtTitle.Text = "Edit Employee Details";
            BtnSave.Content = "Update Details";

            if (emp.ContainsKey("employee_number")) TxtEmployeeNumber.Text = emp["employee_number"].ToString();
            if (emp.ContainsKey("full_name")) TxtFullName.Text = emp["full_name"].ToString();
            if (emp.ContainsKey("designation") && emp["designation"] != null) TxtDesignation.Text = emp["designation"].ToString();
            if (emp.ContainsKey("basic_salary")) TxtBasicSalary.Text = emp["basic_salary"].ToString();
            if (emp.ContainsKey("nic_number") && emp["nic_number"] != null) TxtNicNumber.Text = emp["nic_number"].ToString();
            if (emp.ContainsKey("contact_number") && emp["contact_number"] != null) TxtContactNumber.Text = emp["contact_number"].ToString();
            if (emp.ContainsKey("address") && emp["address"] != null) TxtAddress.Text = emp["address"].ToString();
            if (emp.ContainsKey("bank_name") && emp["bank_name"] != null) TxtBankName.Text = emp["bank_name"].ToString();
            if (emp.ContainsKey("bank_account_number") && emp["bank_account_number"] != null) TxtBankAccount.Text = emp["bank_account_number"].ToString();

            if (emp.ContainsKey("date_joined") && emp["date_joined"] != null)
            {
                DateTime dt;
                if (DateTime.TryParse(emp["date_joined"].ToString(), out dt))
                {
                    DpDateJoined.SelectedDate = dt;
                }
            }

            if (emp.ContainsKey("employment_status") && emp["employment_status"] != null)
            {
                string st = emp["employment_status"].ToString();
                foreach (ComboBoxItem item in CmbStatus.Items)
                {
                    if (item.Content.ToString().Equals(st, StringComparison.OrdinalIgnoreCase))
                    {
                        CmbStatus.SelectedItem = item;
                        break;
                    }
                }
            }
        }

        private void BtnSave_Click(object sender, RoutedEventArgs e)
        {
            string empNum = TxtEmployeeNumber.Text.Trim();
            string fullName = TxtFullName.Text.Trim();
            string salaryStr = TxtBasicSalary.Text.Trim();

            if (string.IsNullOrEmpty(empNum))
            {
                MessageBox.Show("Please enter an Employee Number / ID.", "Validation Error", MessageBoxButton.OK, MessageBoxImage.Warning);
                TxtEmployeeNumber.Focus();
                return;
            }

            if (string.IsNullOrEmpty(fullName))
            {
                MessageBox.Show("Please enter the Full Name.", "Validation Error", MessageBoxButton.OK, MessageBoxImage.Warning);
                TxtFullName.Focus();
                return;
            }

            double basicSalary = 0.0;
            if (!double.TryParse(salaryStr, out basicSalary) || basicSalary < 0)
            {
                MessageBox.Show("Please enter a valid basic monthly salary amount.", "Validation Error", MessageBoxButton.OK, MessageBoxImage.Warning);
                TxtBasicSalary.Focus();
                return;
            }

            string status = "Active";
            if (CmbStatus.SelectedItem != null)
            {
                status = ((ComboBoxItem)CmbStatus.SelectedItem).Content.ToString();
            }

            var payload = new Dictionary<string, object>();
            payload["employee_number"] = empNum;
            payload["full_name"] = fullName;
            payload["designation"] = TxtDesignation.Text.Trim();
            payload["basic_salary"] = basicSalary;
            payload["nic_number"] = TxtNicNumber.Text.Trim();
            payload["contact_number"] = TxtContactNumber.Text.Trim();
            payload["address"] = TxtAddress.Text.Trim();
            payload["date_joined"] = DpDateJoined.SelectedDate.HasValue ? DpDateJoined.SelectedDate.Value.ToString("yyyy-MM-dd") : DateTime.Today.ToString("yyyy-MM-dd");
            payload["employment_status"] = status;
            payload["bank_name"] = TxtBankName.Text.Trim();
            payload["bank_account_number"] = TxtBankAccount.Text.Trim();

            Dictionary<string, object> res;
            if (isEditMode)
            {
                res = ApiClient.Put(string.Format("/api/employees/{0}", employeeId), payload);
            }
            else
            {
                res = ApiClient.Post("/api/employees", payload);
            }

            if (res != null && res.ContainsKey("success") && Convert.ToBoolean(res["success"]))
            {
                DialogResult = true;
                Close();
            }
            else
            {
                string msg = (res != null && res.ContainsKey("error") && res["error"] != null) ? res["error"].ToString() :
                             (res != null && res.ContainsKey("message") && res["message"] != null) ? res["message"].ToString() :
                             "Error saving employee record.";
                MessageBox.Show(msg, "Save Failed", MessageBoxButton.OK, MessageBoxImage.Error);
            }
        }

        private void BtnCancel_Click(object sender, RoutedEventArgs e)
        {
            DialogResult = false;
            Close();
        }
    }
}
