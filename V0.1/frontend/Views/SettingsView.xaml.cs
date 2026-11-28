using System;
using System.Collections.Generic;
using System.Windows;
using System.Windows.Controls;
using Microsoft.Win32;
using PayrollManagement.Services;

namespace PayrollManagement.Views
{
    public partial class SettingsView : UserControl
    {
        private bool isLoaded = false;

        public SettingsView()
        {
            InitializeComponent();
            isLoaded = true;
        }

        public void RefreshData()
        {
            if (TxtCompanyName == null || GridBackups == null) return;
            LoadSettings();
            LoadBackups();
        }

        private void LoadSettings()
        {
            var res = ApiClient.Get("/api/settings");
            if (res != null && res.ContainsKey("data"))
            {
                var data = res["data"] as Dictionary<string, object>;
                if (data != null)
                {
                    if (data.ContainsKey("db_path"))
                    {
                        TxtDbPath.Text = data["db_path"].ToString();
                    }

                    if (data.ContainsKey("company"))
                    {
                        var comp = data["company"] as Dictionary<string, object>;
                        if (comp != null)
                        {
                            if (comp.ContainsKey("name") && comp["name"] != null) TxtCompanyName.Text = comp["name"].ToString();
                            if (comp.ContainsKey("epf_employer_no") && comp["epf_employer_no"] != null) TxtCompanyEpfNo.Text = comp["epf_employer_no"].ToString();
                            if (comp.ContainsKey("address") && comp["address"] != null) TxtCompanyAddress.Text = comp["address"].ToString();
                            if (comp.ContainsKey("phone") && comp["phone"] != null) TxtCompanyPhone.Text = comp["phone"].ToString();
                            if (comp.ContainsKey("payroll_currency") && comp["payroll_currency"] != null) TxtCurrency.Text = comp["payroll_currency"].ToString();
                            if (comp.ContainsKey("currency_symbol") && comp["currency_symbol"] != null) TxtCurrencySymbol.Text = comp["currency_symbol"].ToString();
                        }
                    }

                    if (data.ContainsKey("shift"))
                    {
                        var shift = data["shift"] as Dictionary<string, object>;
                        if (shift != null)
                        {
                            if (shift.ContainsKey("start_time") && shift["start_time"] != null) TxtShiftStart.Text = shift["start_time"].ToString();
                            if (shift.ContainsKey("end_time") && shift["end_time"] != null) TxtShiftEnd.Text = shift["end_time"].ToString();
                            if (shift.ContainsKey("ot_multiplier") && shift["ot_multiplier"] != null) TxtOtMultiplier.Text = shift["ot_multiplier"].ToString();
                        }
                    }

                    if (data.ContainsKey("settings"))
                    {
                        var set = data["settings"] as Dictionary<string, object>;
                        if (set != null)
                        {
                            if (set.ContainsKey("employee_epf_percentage")) TxtEmpEpfRate.Text = set["employee_epf_percentage"].ToString();
                            if (set.ContainsKey("employer_epf_percentage")) TxtEmprEpfRate.Text = set["employer_epf_percentage"].ToString();
                            if (set.ContainsKey("employer_etf_percentage")) TxtEmprEtfRate.Text = set["employer_etf_percentage"].ToString();

                            bool isCustom = set.ContainsKey("statutory_calculation_mode") && set["statutory_calculation_mode"].ToString() == "custom";
                            if (isCustom)
                            {
                                RbStatutoryCustom.IsChecked = true;
                            }
                            else
                            {
                                RbStatutoryStandard.IsChecked = true;
                            }

                            if (set.ContainsKey("custom_employee_etf_percentage")) TxtCustomEmpDeduction.Text = set["custom_employee_etf_percentage"].ToString();
                            if (set.ContainsKey("custom_employer_etf_percentage")) TxtCustomEmprContrib.Text = set["custom_employer_etf_percentage"].ToString();
                            if (set.ContainsKey("custom_epf_percentage")) TxtCustomSecRate.Text = set["custom_epf_percentage"].ToString();
                        }
                    }
                }
            }
        }

        private void LoadBackups()
        {
            var res = ApiClient.Get("/api/backups");
            if (res != null && res.ContainsKey("data"))
            {
                var list = res["data"] as System.Collections.ArrayList;
                GridBackups.ItemsSource = list;
            }
        }

        private void RbStatutory_Checked(object sender, RoutedEventArgs e)
        {
            if (!isLoaded || PnlStandardStatutory == null || PnlCustomStatutory == null) return;
            bool isCustom = RbStatutoryCustom != null && RbStatutoryCustom.IsChecked == true;
            PnlStandardStatutory.Visibility = isCustom ? Visibility.Collapsed : Visibility.Visible;
            PnlCustomStatutory.Visibility = isCustom ? Visibility.Visible : Visibility.Collapsed;
        }

        private void BtnSaveSettings_Click(object sender, RoutedEventArgs e)
        {
            var company = new Dictionary<string, object>();
            company["name"] = TxtCompanyName.Text.Trim();
            company["epf_employer_no"] = TxtCompanyEpfNo.Text.Trim();
            company["address"] = TxtCompanyAddress.Text.Trim();
            company["phone"] = TxtCompanyPhone.Text.Trim();
            company["payroll_currency"] = TxtCurrency.Text.Trim();
            company["currency_symbol"] = TxtCurrencySymbol.Text.Trim();

            var shift = new Dictionary<string, object>();
            shift["name"] = "Standard Day Shift";
            shift["start_time"] = TxtShiftStart.Text.Trim();
            shift["end_time"] = TxtShiftEnd.Text.Trim();
            double otMult = 1.5;
            double.TryParse(TxtOtMultiplier.Text.Trim(), out otMult);
            shift["ot_multiplier"] = otMult;

            var settings = new Dictionary<string, object>();
            settings["employee_epf_percentage"] = TxtEmpEpfRate.Text.Trim();
            settings["employer_epf_percentage"] = TxtEmprEpfRate.Text.Trim();
            settings["employer_etf_percentage"] = TxtEmprEtfRate.Text.Trim();
            settings["statutory_calculation_mode"] = (RbStatutoryCustom.IsChecked == true) ? "custom" : "statutory_sri_lanka";
            settings["custom_employee_etf_percentage"] = TxtCustomEmpDeduction.Text.Trim();
            settings["custom_employer_etf_percentage"] = TxtCustomEmprContrib.Text.Trim();
            settings["custom_epf_percentage"] = TxtCustomSecRate.Text.Trim();

            var payload = new Dictionary<string, object>();
            payload["company"] = company;
            payload["shift"] = shift;
            payload["settings"] = settings;

            var res = ApiClient.Post("/api/settings", payload);
            if (res != null && res.ContainsKey("success") && Convert.ToBoolean(res["success"]))
            {
                MessageBox.Show("Settings and configuration saved successfully!", "Success", MessageBoxButton.OK, MessageBoxImage.Information);
                RefreshData();
            }
            else
            {
                MessageBox.Show("Failed to save settings.", "Error", MessageBoxButton.OK, MessageBoxImage.Error);
            }
        }

        private void BtnCreateBackup_Click(object sender, RoutedEventArgs e)
        {
            var payload = new Dictionary<string, object>();
            payload["backup_type"] = "Manual";
            payload["notes"] = "User manual backup from settings screen";

            var res = ApiClient.Post("/api/backups/create", payload);
            if (res != null && res.ContainsKey("success") && Convert.ToBoolean(res["success"]))
            {
                MessageBox.Show(
                    string.Format("Database backup created successfully!\n\nFile: {0}\nSize: {1} KB", res["filename"], res["size_kb"]),
                    "Backup Complete",
                    MessageBoxButton.OK,
                    MessageBoxImage.Information
                );
                LoadBackups();
            }
            else
            {
                MessageBox.Show("Failed to create backup.", "Backup Error", MessageBoxButton.OK, MessageBoxImage.Error);
            }
        }

        private void BtnRestoreBackup_Click(object sender, RoutedEventArgs e)
        {
            var ofd = new OpenFileDialog();
            ofd.Filter = "SQLite Database Backup (*.db)|*.db";
            ofd.Title = "Select Backup File to Restore";

            if (ofd.ShowDialog() == true)
            {
                var confirm = MessageBox.Show(
                    string.Format("Are you sure you want to restore database from:\n{0}?\n\nA safety pre-restore backup of the current database will automatically be created first.", ofd.FileName),
                    "Confirm Database Restore",
                    MessageBoxButton.YesNo,
                    MessageBoxImage.Warning
                );

                if (confirm == MessageBoxResult.Yes)
                {
                    var payload = new Dictionary<string, object>();
                    payload["source_path"] = ofd.FileName;

                    var res = ApiClient.Post("/api/backups/restore", payload);
                    if (res != null && res.ContainsKey("success") && Convert.ToBoolean(res["success"]))
                    {
                        MessageBox.Show(res["message"].ToString(), "Restore Successful", MessageBoxButton.OK, MessageBoxImage.Information);
                        RefreshData();
                    }
                    else
                    {
                        string msg = res != null && res.ContainsKey("message") ? res["message"].ToString() : "Restore failed.";
                        MessageBox.Show(msg, "Restore Error", MessageBoxButton.OK, MessageBoxImage.Error);
                    }
                }
            }
        }
    }
}
