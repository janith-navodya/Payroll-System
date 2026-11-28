using System;
using System.Diagnostics;
using System.IO;
using System.Threading;

namespace PayrollManagement.Services
{
    public static class BackendProcessManager
    {
        private static Process backendProcess = null;

        public static bool EnsureBackendRunning()
        {
            if (ApiClient.CheckHealth())
            {
                return true;
            }

            // Start backend process
            string appDir = AppDomain.CurrentDomain.BaseDirectory;
            string workspaceDir = Path.GetFullPath(Path.Combine(appDir, @"..\..\..")); // in dev mode
            if (!Directory.Exists(Path.Combine(workspaceDir, "backend")))
            {
                workspaceDir = Path.GetFullPath(Path.Combine(appDir, @".."));
            }
            if (!Directory.Exists(Path.Combine(workspaceDir, "backend")))
            {
                workspaceDir = appDir; // production installed mode
            }

            string backendScript = Path.Combine(workspaceDir, "backend", "server.py");
            if (!File.Exists(backendScript))
            {
                backendScript = Path.Combine(appDir, "backend", "server.py");
            }

            // Find python
            string pythonExe = "python.exe";
            if (File.Exists(Path.Combine(appDir, "python", "python.exe")))
            {
                pythonExe = Path.Combine(appDir, "python", "python.exe");
            }

            try
            {
                var psi = new ProcessStartInfo();
                psi.FileName = pythonExe;
                psi.Arguments = "-u -m backend.server 54321";
                psi.WorkingDirectory = workspaceDir;
                psi.CreateNoWindow = true;
                psi.UseShellExecute = false;
                psi.WindowStyle = ProcessWindowStyle.Hidden;

                backendProcess = Process.Start(psi);

                // Wait up to 10 seconds for backend to start
                for (int i = 0; i < 20; i++)
                {
                    Thread.Sleep(500);
                    if (ApiClient.CheckHealth())
                    {
                        return true;
                    }
                }
            }
            catch (Exception ex)
            {
                Trace.WriteLine("Failed to launch Python backend: " + ex.Message);
            }

            return ApiClient.CheckHealth();
        }

        public static void StopBackend()
        {
            try
            {
                ApiClient.Post("/api/shutdown", new object());
            }
            catch { }

            try
            {
                if (backendProcess != null && !backendProcess.HasExited)
                {
                    backendProcess.Kill();
                    backendProcess.Dispose();
                    backendProcess = null;
                }
            }
            catch { }
        }
    }
}
