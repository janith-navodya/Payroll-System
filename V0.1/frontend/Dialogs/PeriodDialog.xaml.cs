using System;
using System.Collections.Generic;
using System.Windows;
using PayrollManagement.Services;

namespace PayrollManagement.Dialogs
{
    public partial class PeriodDialog : Window
    {
        public PeriodDialog()
        {
            InitializeComponent();
            DateTime today = DateTime.Today;
            DpStartDate.SelectedDate = new DateTime(today.Year, today.Month, 1);
            DpEndDate.SelectedDate = new DateTime(today.Year, today.Month, DateTime.DaysInMonth(today.Year, today.Month));
            TxtPeriodName.Text = today.ToString("MMMM yyyy");
        }

        private void BtnCreate_Click(object sender, RoutedEventArgs e)
        {
            string pName = TxtPeriodName.Text.Trim();
            if (string.IsNullOrEmpty(pName))
            {
                MessageBox.Show("Please enter a period name.", "Validation Error", MessageBoxButton.OK, MessageBoxImage.Warning);
                TxtPeriodName.Focus();
                return;
            }

            if (!DpStartDate.SelectedDate.HasValue || !DpEndDate.SelectedDate.HasValue)
            {
                MessageBox.Show("Please select both start and end dates.", "Validation Error", MessageBoxButton.OK, MessageBoxImage.Warning);
                return;
            }

            if (DpEndDate.SelectedDate.Value < DpStartDate.SelectedDate.Value)
            {
                MessageBox.Show("End date cannot be earlier than start date.", "Validation Error", MessageBoxButton.OK, MessageBoxImage.Warning);
                return;
            }

            int divisor = 25;
            if (!int.TryParse(TxtDivisor.Text.Trim(), out divisor) || divisor <= 0)
            {
                MessageBox.Show("Please enter a valid positive working-days divisor (e.g. 25, 26).", "Validation Error", MessageBoxButton.OK, MessageBoxImage.Warning);
                TxtDivisor.Focus();
                return;
            }

            double otMult = 1.5;
            double.TryParse(TxtOtMultiplier.Text.Trim(), out otMult);

            var payload = new Dictionary<string, object>();
            payload["period_name"] = pName;
            payload["start_date"] = DpStartDate.SelectedDate.Value.ToString("yyyy-MM-dd");
            payload["end_date"] = DpEndDate.SelectedDate.Value.ToString("yyyy-MM-dd");
            payload["working_days_divisor"] = divisor;
            payload["ot_multiplier"] = otMult;
            payload["notes"] = TxtNotes.Text.Trim();

            var res = ApiClient.Post("/api/periods", payload);
            if (res != null && res.ContainsKey("success") && Convert.ToBoolean(res["success"]))
            {
                DialogResult = true;
                Close();
            }
            else
            {
                string msg = res != null && res.ContainsKey("error") ? res["error"].ToString() : "Failed to create period.";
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
