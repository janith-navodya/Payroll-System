using System;
using System.Windows;
using PayrollManagement.Services;

namespace PayrollManagement
{
    public partial class App : Application
    {
        protected override void OnStartup(StartupEventArgs e)
        {
            base.OnStartup(e);

            // Ensure python backend runs locally
            bool ok = BackendProcessManager.EnsureBackendRunning();
            if (!ok)
            {
                MessageBox.Show(
                    "Warning: Could not connect to the local Python calculation backend.\nPlease ensure Python 3.x is installed or backend server is running on port 54321.",
                    "Backend Connection",
                    MessageBoxButton.OK,
                    MessageBoxImage.Warning
                );
            }
        }

        protected override void OnExit(ExitEventArgs e)
        {
            BackendProcessManager.StopBackend();
            base.OnExit(e);
        }
    }
}
