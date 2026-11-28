using System;
using System.Collections.Generic;
using System.Windows;
using PayrollManagement.Services;

namespace PayrollManagement.Dialogs
{
    public partial class EmployeeHistoryDialog : Window
    {
        public EmployeeHistoryDialog(int empId)
        {
            InitializeComponent();
            LoadData(empId);
        }

        private void LoadData(int empId)
        {
            var res = ApiClient.Get(string.Format("/api/employees/{0}/history", empId));
            if (res != null && res.ContainsKey("data"))
            {
                var data = res["data"] as Dictionary<string, object>;
                if (data != null)
                {
                    if (data.ContainsKey("employee"))
                    {
                        var emp = data["employee"] as Dictionary<string, object>;
                        if (emp != null)
                        {
                            TxtEmpName.Text = string.Format("{0} ({1})", emp["full_name"], emp["employee_number"]);
                            TxtEmpSubtitle.Text = string.Format("Designation: {0}  |  Basic Salary: Rs. {1:N2}", emp["designation"], Convert.ToDouble(emp["basic_salary"]));
                        }
                    }

                    if (data.ContainsKey("attendance"))
                    {
                        var attList = data["attendance"] as System.Collections.ArrayList;
                        GridHistoryAttendance.ItemsSource = attList;
                    }

                    if (data.ContainsKey("payroll"))
                    {
                        var payList = data["payroll"] as System.Collections.ArrayList;
                        var formattedPay = new List<Dictionary<string, object>>();
                        if (payList != null)
                        {
                            foreach (var p in payList)
                            {
                                var d = p as Dictionary<string, object>;
                                if (d != null)
                                {
                                    d["basic_salary_fmt"] = string.Format("Rs. {0:N2}", Convert.ToDouble(d["basic_salary"]));
                                    d["ot_amount_fmt"] = string.Format("Rs. {0:N2}", Convert.ToDouble(d["ot_amount"]));
                                    d["late_ded_fmt"] = string.Format("Rs. {0:N2}", Convert.ToDouble(d["late_deduction"]));
                                    d["gross_fmt"] = string.Format("Rs. {0:N2}", Convert.ToDouble(d["gross_earnings"]));
                                    d["epf_fmt"] = string.Format("Rs. {0:N2}", Convert.ToDouble(d["employee_epf"]));
                                    d["total_ded_fmt"] = string.Format("Rs. {0:N2}", Convert.ToDouble(d["total_deductions"]));
                                    d["net_fmt"] = string.Format("Rs. {0:N2}", Convert.ToDouble(d["net_salary"]));
                                    formattedPay.Add(d);
                                }
                            }
                        }
                        GridHistoryPayroll.ItemsSource = formattedPay;
                    }
                }
            }
        }

        private void BtnClose_Click(object sender, RoutedEventArgs e)
        {
            Close();
        }
    }
}
