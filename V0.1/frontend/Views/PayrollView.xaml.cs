using System;
using System.Collections.Generic;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Media;
using Microsoft.Win32;
using PayrollManagement.Services;
using PayrollManagement.Dialogs;

namespace PayrollManagement.Views
{
    public partial class PayrollView : UserControl
    {
        private List<Dictionary<string, object>> periods = new List<Dictionary<string, object>>();
        private List<Dictionary<string, object>> payrollRows = new List<Dictionary<string, object>>();
        private int currentPeriodId = 0;
        private bool isCurrentApproved = false;
        private bool isLoaded = false;

        public PayrollView()
        {
            InitializeComponent();
            isLoaded = true;
        }

        public void RefreshData()
        {
            if (CmbPeriods == null || GridPayrollSheet == null) return;
            LoadPeriods();
        }

        private void LoadPeriods()
        {
            if (CmbPeriods == null) return;

            var res = ApiClient.Get("/api/periods");
            periods.Clear();
            CmbPeriods.Items.Clear();

            int selectedIdx = -1;
            if (res != null && res.ContainsKey("data"))
            {
                var list = res["data"] as System.Collections.ArrayList;
                if (list != null)
                {
                    int i = 0;
                    foreach (var item in list)
                    {
                        var dict = item as Dictionary<string, object>;
                        if (dict != null)
                        {
                            periods.Add(dict);
                            string pName = dict.ContainsKey("period_name") && dict["period_name"] != null ? dict["period_name"].ToString() : "Period";
                            string dates = string.Format("{0} ({1} to {2})", pName, dict["start_date"], dict["end_date"]);
                            CmbPeriods.Items.Add(dates);

                            if (Convert.ToInt32(dict["id"]) == currentPeriodId)
                            {
                                selectedIdx = i;
                            }
                            i++;
                        }
                    }
                }
            }

            if (periods.Count > 0)
            {
                CmbPeriods.SelectedIndex = selectedIdx >= 0 ? selectedIdx : 0;
            }
            else
            {
                if (TxtPeriodStatusBadge != null) TxtPeriodStatusBadge.Text = "No Periods";
                if (GridPayrollSheet != null) GridPayrollSheet.ItemsSource = null;
            }
        }

        private void CmbPeriods_SelectionChanged(object sender, SelectionChangedEventArgs e)
        {
            if (!isLoaded || CmbPeriods == null) return;
            int idx = CmbPeriods.SelectedIndex;
            if (idx >= 0 && idx < periods.Count)
            {
                var p = periods[idx];
                currentPeriodId = Convert.ToInt32(p["id"]);
                LoadPayrollPreview(currentPeriodId);
            }
        }

        private void LoadPayrollPreview(int periodId)
        {
            if (GridPayrollSheet == null) return;

            var res = ApiClient.Get(string.Format("/api/payroll/preview?period_id={0}", periodId));
            payrollRows.Clear();

            if (res != null && res.ContainsKey("data"))
            {
                var data = res["data"] as Dictionary<string, object>;
                if (data != null)
                {
                    isCurrentApproved = data.ContainsKey("is_approved") && Convert.ToBoolean(data["is_approved"]);
                    if (isCurrentApproved)
                    {
                        if (TxtPeriodStatusBadge != null) TxtPeriodStatusBadge.Text = "APPROVED / LOCKED";
                        if (BadgePeriodStatus != null) BadgePeriodStatus.Background = new SolidColorBrush(Color.FromRgb(22, 101, 52));
                        if (TxtPeriodStatusBadge != null) TxtPeriodStatusBadge.Foreground = new SolidColorBrush(Color.FromRgb(220, 252, 231));
                        if (BtnApprovePayroll != null)
                        {
                            BtnApprovePayroll.IsEnabled = false;
                            BtnApprovePayroll.Content = "✓ Approved";
                        }
                    }
                    else
                    {
                        if (TxtPeriodStatusBadge != null) TxtPeriodStatusBadge.Text = "DRAFT / EDITABLE";
                        if (BadgePeriodStatus != null) BadgePeriodStatus.Background = new SolidColorBrush(Color.FromRgb(120, 53, 15));
                        if (TxtPeriodStatusBadge != null) TxtPeriodStatusBadge.Foreground = new SolidColorBrush(Color.FromRgb(254, 243, 199));
                        if (BtnApprovePayroll != null)
                        {
                            BtnApprovePayroll.IsEnabled = true;
                            BtnApprovePayroll.Content = "🔒 Approve & Finalize";
                        }
                    }

                    if (data.ContainsKey("rows"))
                    {
                        var rList = data["rows"] as System.Collections.ArrayList;
                        if (rList != null)
                        {
                            foreach (var item in rList)
                            {
                                var r = item as Dictionary<string, object>;
                                if (r != null)
                                {
                                    FormatPayrollRow(r);
                                    payrollRows.Add(r);
                                }
                            }
                        }
                    }

                    if (data.ContainsKey("totals"))
                    {
                        var t = data["totals"] as Dictionary<string, object>;
                        if (t != null)
                        {
                            if (TxtTotalGross != null) TxtTotalGross.Text = string.Format("Rs. {0:N2}", SafeGetDouble(t, "total_gross"));
                            if (TxtTotalDeductions != null) TxtTotalDeductions.Text = string.Format("Rs. {0:N2}", SafeGetDouble(t, "total_employee_deductions"));
                            if (TxtTotalNet != null) TxtTotalNet.Text = string.Format("Rs. {0:N2}", SafeGetDouble(t, "total_net"));
                            if (TxtTotalEmployer != null) TxtTotalEmployer.Text = string.Format("Rs. {0:N2}", SafeGetDouble(t, "total_employer_contributions"));
                        }
                    }
                }
            }

            GridPayrollSheet.ItemsSource = null;
            GridPayrollSheet.ItemsSource = payrollRows;
        }

        private double SafeGetDouble(Dictionary<string, object> dict, string key)
        {
            if (dict != null && dict.ContainsKey(key) && dict[key] != null)
            {
                double val;
                if (double.TryParse(dict[key].ToString(), out val)) return val;
            }
            return 0.0;
        }

        private void FormatPayrollRow(Dictionary<string, object> r)
        {
            r["basic_salary_fmt"] = string.Format("Rs. {0:N2}", SafeGetDouble(r, "basic_salary"));
            r["ot_amount_fmt"] = string.Format("Rs. {0:N2}", SafeGetDouble(r, "ot_amount"));
            r["late_ded_fmt"] = string.Format("Rs. {0:N2}", SafeGetDouble(r, "late_deduction"));
            r["att_bonus_fmt"] = string.Format("Rs. {0:N2}", SafeGetDouble(r, "attendance_bonus"));
            r["other_bonus_fmt"] = string.Format("Rs. {0:N2}", SafeGetDouble(r, "other_bonuses"));
            r["allow_fmt"] = string.Format("Rs. {0:N2}", SafeGetDouble(r, "allowances"));
            r["gross_fmt"] = string.Format("Rs. {0:N2}", SafeGetDouble(r, "gross_earnings"));
            r["advance_fmt"] = string.Format("Rs. {0:N2}", SafeGetDouble(r, "advance_deduction"));
            r["loan_fmt"] = string.Format("Rs. {0:N2}", SafeGetDouble(r, "loan_deduction"));
            r["other_ded_fmt"] = string.Format("Rs. {0:N2}", SafeGetDouble(r, "other_deductions"));
            r["emp_epf_fmt"] = string.Format("Rs. {0:N2}", SafeGetDouble(r, "employee_epf"));
            r["tot_ded_fmt"] = string.Format("Rs. {0:N2}", SafeGetDouble(r, "total_deductions"));
            r["net_fmt"] = string.Format("Rs. {0:N2}", SafeGetDouble(r, "net_salary"));
            r["empr_epf_fmt"] = string.Format("Rs. {0:N2}", SafeGetDouble(r, "employer_epf"));
            r["empr_etf_fmt"] = string.Format("Rs. {0:N2}", SafeGetDouble(r, "employer_etf"));
            r["tot_cont_fmt"] = string.Format("Rs. {0:N2}", SafeGetDouble(r, "total_contributions"));
        }

        private void BtnNewPeriod_Click(object sender, RoutedEventArgs e)
        {
            var dlg = new PeriodDialog();
            dlg.Owner = Window.GetWindow(this);
            if (dlg.ShowDialog() == true)
            {
                RefreshData();
            }
        }

        private void BtnDeletePeriod_Click(object sender, RoutedEventArgs e)
        {
            if (currentPeriodId <= 0 || CmbPeriods == null || CmbPeriods.SelectedItem == null)
            {
                MessageBox.Show("Please select a payroll period to delete.", "Notice", MessageBoxButton.OK, MessageBoxImage.Information);
                return;
            }

            int idx = CmbPeriods.SelectedIndex;
            string periodName = "Selected Period";
            if (idx >= 0 && idx < periods.Count && periods[idx].ContainsKey("period_name"))
            {
                periodName = periods[idx]["period_name"].ToString();
            }

            var confirm = MessageBox.Show(
                string.Format("Are you sure you want to delete the payroll period '{0}'?\n\nThis will remove this period and clear any associated payroll runs for this period.\n\nNote: General employee details and attendance entries are preserved.", periodName),
                "Confirm Delete Payroll Period",
                MessageBoxButton.YesNo,
                MessageBoxImage.Warning
            );

            if (confirm == MessageBoxResult.Yes)
            {
                var res = ApiClient.Post(string.Format("/api/periods/delete?id={0}", currentPeriodId), new Dictionary<string, object>());
                if (res != null && res.ContainsKey("success") && Convert.ToBoolean(res["success"]))
                {
                    MessageBox.Show("Payroll period deleted successfully.", "Period Deleted", MessageBoxButton.OK, MessageBoxImage.Information);
                    LoadPeriods();
                }
                else
                {
                    string err = (res != null && res.ContainsKey("error")) ? res["error"].ToString() : "Failed to delete payroll period.";
                    MessageBox.Show(err, "Delete Failed", MessageBoxButton.OK, MessageBoxImage.Error);
                }
            }
        }

        private void BtnAddBonus_Click(object sender, RoutedEventArgs e)
        {
            if (currentPeriodId <= 0)
            {
                MessageBox.Show("Please create or select a payroll period first.", "Info", MessageBoxButton.OK, MessageBoxImage.Information);
                return;
            }
            var dlg = new BonusDialog(currentPeriodId);
            dlg.Owner = Window.GetWindow(this);
            if (dlg.ShowDialog() == true)
            {
                LoadPayrollPreview(currentPeriodId);
            }
        }

        private void BtnAddDeduction_Click(object sender, RoutedEventArgs e)
        {
            if (currentPeriodId <= 0)
            {
                MessageBox.Show("Please create or select a payroll period first.", "Info", MessageBoxButton.OK, MessageBoxImage.Information);
                return;
            }
            var dlg = new DeductionDialog(currentPeriodId);
            dlg.Owner = Window.GetWindow(this);
            if (dlg.ShowDialog() == true)
            {
                LoadPayrollPreview(currentPeriodId);
            }
        }

        private void BtnApprovePayroll_Click(object sender, RoutedEventArgs e)
        {
            if (currentPeriodId <= 0) return;

            var confirm = MessageBox.Show(
                "Are you sure you want to approve and finalize this payroll period?\n\nOnce approved:\n- Exact calculations and rates will be preserved as a permanent snapshot.\n- Active loan installment deductions will reduce remaining balances.\n- The payroll sheet will be finalized for banking and payslips.",
                "Confirm Final Approval",
                MessageBoxButton.YesNo,
                MessageBoxImage.Question
            );

            if (confirm == MessageBoxResult.Yes)
            {
                var payload = new Dictionary<string, object>();
                payload["period_id"] = currentPeriodId;
                payload["approved_by"] = "Authorized Manager";

                var res = ApiClient.Post("/api/payroll/approve", payload);
                if (res != null && res.ContainsKey("success") && Convert.ToBoolean(res["success"]))
                {
                    MessageBox.Show("Payroll approved and finalized successfully!", "Success", MessageBoxButton.OK, MessageBoxImage.Information);
                    LoadPeriods();
                }
                else
                {
                    string err = res != null && res.ContainsKey("message") ? res["message"].ToString() : "Approval failed.";
                    MessageBox.Show(err, "Approval Error", MessageBoxButton.OK, MessageBoxImage.Error);
                }
            }
        }

        private void BtnExportExcel_Click(object sender, RoutedEventArgs e)
        {
            if (currentPeriodId <= 0) return;

            var sfd = new SaveFileDialog();
            sfd.Filter = "Excel Workbook (*.xlsx)|*.xlsx";
            sfd.FileName = string.Format("Payroll_Statement_Period_{0}.xlsx", currentPeriodId);

            if (sfd.ShowDialog() == true)
            {
                var payload = new Dictionary<string, object>();
                payload["period_id"] = currentPeriodId;
                payload["filepath"] = sfd.FileName;

                var res = ApiClient.Post("/api/payroll/export_excel", payload);
                if (res != null && res.ContainsKey("success") && Convert.ToBoolean(res["success"]))
                {
                    var open = MessageBox.Show(
                        string.Format("Excel payroll sheet generated successfully at:\n{0}\n\nWould you like to open it now?", sfd.FileName),
                        "Export Successful",
                        MessageBoxButton.YesNo,
                        MessageBoxImage.Information
                    );
                    if (open == MessageBoxResult.Yes)
                    {
                        System.Diagnostics.Process.Start(sfd.FileName);
                    }
                }
                else
                {
                    MessageBox.Show("Failed to export Excel file.", "Export Error", MessageBoxButton.OK, MessageBoxImage.Error);
                }
            }
        }

        private void BtnViewDetail_Click(object sender, RoutedEventArgs e)
        {
            var btn = sender as Button;
            var row = btn != null ? btn.DataContext as Dictionary<string, object> : null;
            if (row != null)
            {
                var dlg = new PayrollDetailDialog(row);
                dlg.Owner = Window.GetWindow(this);
                dlg.ShowDialog();
            }
        }
    }
}
