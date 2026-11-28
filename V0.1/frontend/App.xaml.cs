using System;
using System.IO;
using System.Windows;
using PayrollManagement.Services;

namespace PayrollManagement
{
    public partial class App : Application
    {
        protected override void OnStartup(StartupEventArgs e)
        {
            base.OnStartup(e);

            // Global exception logging & error handling
            DispatcherUnhandledException += (s, args) =>
            {
                try
                {
                    File.AppendAllText("error.log", string.Format("[{0}] Dispatcher Exception: {1}\n", DateTime.Now, args.Exception));
                }
                catch { }

                MessageBox.Show(
                    "An unexpected error occurred: " + args.Exception.Message + "\n\nDetails have been logged to error.log.",
                    "Application Notice",
                    MessageBoxButton.OK,
                    MessageBoxImage.Warning
                );
                args.Handled = true; // Prevent application crash
            };

            AppDomain.CurrentDomain.UnhandledException += (s, args) =>
            {
                try
                {
                    File.AppendAllText("error.log", string.Format("[{0}] Domain Unhandled: {1}\n", DateTime.Now, args.ExceptionObject));
                }
                catch { }
            };

            // Initialize theme (Default to eye-friendly Dark Mode)
            ThemeManager.Initialize();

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
