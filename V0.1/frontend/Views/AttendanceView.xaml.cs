using System;
using System.Collections.Generic;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Media;
using PayrollManagement.Services;

namespace PayrollManagement.Views
{
    public partial class AttendanceView : UserControl
    {
        private List<Dictionary<string, object>> attendanceRows = new List<Dictionary<string, object>>();
        private bool isLoaded = false;

        public AttendanceView()
        {
            InitializeComponent();
            isLoaded = true;
            DpAttendanceDate.SelectedDate = DateTime.Today;
        }

        public void RefreshData()
        {
            if (GridDailyAttendance == null || TxtAttendanceCount == null || DpAttendanceDate == null) return;

            DateTime targetDate = DpAttendanceDate.SelectedDate.HasValue ? DpAttendanceDate.SelectedDate.Value : DateTime.Today;
            string dateStr = targetDate.ToString("yyyy-MM-dd");

            var res = ApiClient.Get("/api/attendance/daily?date=" + dateStr);
            attendanceRows.Clear();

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
                            ApplyFormattingAndCalculations(dict);
                            attendanceRows.Add(dict);
                        }
                    }
                }
            }

            GridDailyAttendance.ItemsSource = null;
            GridDailyAttendance.ItemsSource = attendanceRows;
            TxtAttendanceCount.Text = string.Format("Total Employees in Sheet: {0}", attendanceRows.Count);
        }

        private void ApplyFormattingAndCalculations(Dictionary<string, object> dict)
        {
            int lateMins = dict.ContainsKey("late_minutes") ? Convert.ToInt32(dict["late_minutes"]) : 0;
            double otHrs = dict.ContainsKey("ot_hours") ? Convert.ToDouble(dict["ot_hours"]) : 0.0;

            var defaultBrush = Application.Current != null && Application.Current.Resources.Contains("TextMainBrush")
                ? (Brush)Application.Current.Resources["TextMainBrush"]
                : new SolidColorBrush(Color.FromRgb(248, 250, 252));

            dict["late_color"] = lateMins > 0 ? new SolidColorBrush(Color.FromRgb(239, 68, 68)) : defaultBrush;
            dict["late_font_weight"] = lateMins > 0 ? FontWeights.Bold : FontWeights.Normal;

            dict["ot_color"] = otHrs > 0 ? new SolidColorBrush(Color.FromRgb(34, 197, 94)) : defaultBrush;
            dict["ot_font_weight"] = otHrs > 0 ? FontWeights.Bold : FontWeights.Normal;
        }

        private void DpAttendanceDate_SelectedDateChanged(object sender, SelectionChangedEventArgs e)
        {
            if (!isLoaded) return;
            RefreshData();
        }

        private void BtnPrevDay_Click(object sender, RoutedEventArgs e)
        {
            if (DpAttendanceDate != null)
            {
                DateTime current = DpAttendanceDate.SelectedDate ?? DateTime.Today;
                DpAttendanceDate.SelectedDate = current.AddDays(-1);
            }
        }

        private void BtnNextDay_Click(object sender, RoutedEventArgs e)
        {
            if (DpAttendanceDate != null)
            {
                DateTime current = DpAttendanceDate.SelectedDate ?? DateTime.Today;
                DpAttendanceDate.SelectedDate = current.AddDays(1);
            }
        }

        private void BtnToday_Click(object sender, RoutedEventArgs e)
        {
            if (DpAttendanceDate != null)
            {
                DpAttendanceDate.SelectedDate = DateTime.Today;
            }
        }

        private void TxtTime_LostFocus(object sender, RoutedEventArgs e)
        {
            var tb = sender as TextBox;
            var row = tb != null ? tb.DataContext as Dictionary<string, object> : null;
            if (row != null)
            {
                RecalculateRow(row);
            }
        }

        private void RecalculateRow(Dictionary<string, object> row)
        {
            string inStr = row.ContainsKey("in_time") && row["in_time"] != null ? row["in_time"].ToString().Trim() : "";
            string outStr = row.ContainsKey("out_time") && row["out_time"] != null ? row["out_time"].ToString().Trim() : "";

            DateTime dtIn, dtOut;
            TimeSpan schedIn = new TimeSpan(8, 0, 0);
            TimeSpan schedOut = new TimeSpan(17, 0, 0);

            int late = 0;
            double ot = 0.0;
            double workedHours = 0.0;

            if (DateTime.TryParse(inStr, out dtIn))
            {
                if (dtIn.TimeOfDay > schedIn)
                {
                    late = (int)(dtIn.TimeOfDay - schedIn).TotalMinutes;
                }
            }

            if (DateTime.TryParse(outStr, out dtOut))
            {
                if (dtOut.TimeOfDay > schedOut)
                {
                    ot = Math.Round((dtOut.TimeOfDay - schedOut).TotalMinutes / 60.0, 2);
                }

                if (DateTime.TryParse(inStr, out dtIn))
                {
                    TimeSpan duration = dtOut.TimeOfDay - dtIn.TimeOfDay;
                    if (duration.TotalMinutes < 0) duration += TimeSpan.FromHours(24);
                    workedHours = Math.Round(duration.TotalHours, 2);
                }
            }

            row["late_minutes"] = late;
            row["ot_hours"] = ot;
            row["working_hours"] = workedHours;

            if (late > 0) row["attendance_status"] = "Late";
            else if (!string.IsNullOrEmpty(inStr) || !string.IsNullOrEmpty(outStr)) row["attendance_status"] = "Present";
            else row["attendance_status"] = "Absent";

            ApplyFormattingAndCalculations(row);
            GridDailyAttendance.Items.Refresh();
        }

        private void BtnFillStandard_Click(object sender, RoutedEventArgs e)
        {
            foreach (var r in attendanceRows)
            {
                r["in_time"] = "08:00";
                r["out_time"] = "17:00";
                r["working_hours"] = 8.00;
                r["late_minutes"] = 0;
                r["ot_hours"] = 0.00;
                r["attendance_status"] = "Present";
                ApplyFormattingAndCalculations(r);
            }
            GridDailyAttendance.Items.Refresh();
        }

        private void BtnSaveAttendance_Click(object sender, RoutedEventArgs e)
        {
            DateTime targetDate = DpAttendanceDate.SelectedDate.HasValue ? DpAttendanceDate.SelectedDate.Value : DateTime.Today;
            var payload = new Dictionary<string, object>();
            payload["date"] = targetDate.ToString("yyyy-MM-dd");

            var cleanRows = new List<Dictionary<string, object>>();
            foreach (var r in attendanceRows)
            {
                var clean = new Dictionary<string, object>();
                clean["employee_id"] = r.ContainsKey("employee_id") ? r["employee_id"] : 0;
                clean["in_time"] = r.ContainsKey("in_time") && r["in_time"] != null ? r["in_time"].ToString().Trim() : "";
                clean["out_time"] = r.ContainsKey("out_time") && r["out_time"] != null ? r["out_time"].ToString().Trim() : "";
                clean["remarks"] = r.ContainsKey("remarks") && r["remarks"] != null ? r["remarks"].ToString().Trim() : "";
                cleanRows.Add(clean);
            }
            payload["rows"] = cleanRows;

            var res = ApiClient.Post("/api/attendance/daily", payload);
            if (res != null && res.ContainsKey("success") && Convert.ToBoolean(res["success"]))
            {
                string msg = res.ContainsKey("message") ? res["message"].ToString() : "Attendance saved successfully.";
                MessageBox.Show(msg, "Success", MessageBoxButton.OK, MessageBoxImage.Information);
                RefreshData();
            }
            else
            {
                string err = "Failed to save attendance.";
                if (res != null)
                {
                    if (res.ContainsKey("error") && res["error"] != null) err = res["error"].ToString();
                    else if (res.ContainsKey("message") && res["message"] != null) err = res["message"].ToString();
                }
                MessageBox.Show(err, "Save Error", MessageBoxButton.OK, MessageBoxImage.Error);
            }
        }
    }
}
