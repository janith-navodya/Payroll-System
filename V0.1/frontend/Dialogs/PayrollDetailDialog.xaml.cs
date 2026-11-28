using System;
using System.Collections.Generic;
using System.Windows;

namespace PayrollManagement.Dialogs
{
    public partial class PayrollDetailDialog : Window
    {
        public PayrollDetailDialog(Dictionary<string, object> row)
        {
            InitializeComponent();
            Populate(row);
        }

        private void Populate(Dictionary<string, object> r)
        {
            TxtEmpHeading.Text = string.Format("{0} ({1})", r["employee_name"], r["employee_number"]);
            TxtDesignationHeading.Text = string.Format("Designation: {0}", r.ContainsKey("designation") ? r["designation"] : "Standard");

            double basic = Convert.ToDouble(r["basic_salary"]);
            double daily = Convert.ToDouble(r["daily_rate"]);
            double hourly = Convert.ToDouble(r["hourly_rate"]);
            double minute = Convert.ToDouble(r["minute_rate"]);

            TxtBasicSalary.Text = string.Format("Rs. {0:N2}", basic);
            TxtDailyRate.Text = string.Format("Rs. {0:N2}", daily);
            TxtHourlyRate.Text = string.Format("Rs. {0:N2}", hourly);
            TxtMinuteRate.Text = string.Format("Rs. {0:N4}", minute);

            int divisor = r.ContainsKey("working_days_divisor") ? Convert.ToInt32(r["working_days_divisor"]) : 25;
            TxtDivisorLabel.Text = string.Format("Divisor: {0} days", divisor);

            int lateMins = Convert.ToInt32(r["late_minutes"]);
            double lateDed = Convert.ToDouble(r["late_deduction"]);
            TxtLateMinutes.Text = string.Format("{0} minutes", lateMins);
            TxtLateRate.Text = string.Format("Rs. {0:N4} / min", minute);
            TxtLateDeduction.Text = string.Format("- Rs. {0:N2}", lateDed);

            double otHours = Convert.ToDouble(r["ot_hours"]);
            double otRate = Convert.ToDouble(r["ot_rate"]);
            double otAmount = Convert.ToDouble(r["ot_amount"]);
            TxtOtHours.Text = string.Format("{0:N2} hours", otHours);
            TxtOtRate.Text = string.Format("Rs. {0:N2} / hr", otRate);
            TxtOtAmount.Text = string.Format("+ Rs. {0:N2}", otAmount);

            // Summary
            TxtSummaryBasic.Text = string.Format("Rs. {0:N2}", basic);
            TxtSummaryOt.Text = string.Format("Rs. {0:N2}", otAmount);
            TxtSummaryAttBonus.Text = string.Format("Rs. {0:N2}", Convert.ToDouble(r["attendance_bonus"]));
            TxtSummaryOtherBonus.Text = string.Format("Rs. {0:N2}", Convert.ToDouble(r["other_bonuses"]));
            TxtSummaryAllowances.Text = string.Format("Rs. {0:N2}", Convert.ToDouble(r["allowances"]));
            TxtSummaryGross.Text = string.Format("Rs. {0:N2}", Convert.ToDouble(r["gross_earnings"]));

            TxtSummaryLate.Text = string.Format("Rs. {0:N2}", lateDed);
            TxtSummaryAdvance.Text = string.Format("Rs. {0:N2}", Convert.ToDouble(r["advance_deduction"]));
            TxtSummaryLoan.Text = string.Format("Rs. {0:N2}", Convert.ToDouble(r["loan_deduction"]));
            TxtSummaryOtherDed.Text = string.Format("Rs. {0:N2}", Convert.ToDouble(r["other_deductions"]));
            TxtSummaryEpf.Text = string.Format("Rs. {0:N2}", Convert.ToDouble(r["employee_epf"]));
            TxtSummaryTotDed.Text = string.Format("Rs. {0:N2}", Convert.ToDouble(r["total_deductions"]));

            TxtSummaryNet.Text = string.Format("Rs. {0:N2}", Convert.ToDouble(r["net_salary"]));

            double emprEpf = Convert.ToDouble(r["employer_epf"]);
            double emprEtf = Convert.ToDouble(r["employer_etf"]);
            TxtEmployerBreakdown.Text = string.Format("Employer EPF: Rs. {0:N2}  |  Employer ETF: Rs. {1:N2}", emprEpf, emprEtf);
        }

        private void BtnClose_Click(object sender, RoutedEventArgs e)
        {
            Close();
        }
    }
}
