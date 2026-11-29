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

            string standaloneServer = Path.Combine(appDir, "server.exe");
            if (!File.Exists(standaloneServer))
            {
                standaloneServer = Path.Combine(appDir, "backend", "server.exe");
            }
            if (!File.Exists(standaloneServer))
            {
                standaloneServer = Path.Combine(workspaceDir, "backend", "server.exe");
            }

            try
            {
                var psi = new ProcessStartInfo();
                if (File.Exists(standaloneServer))
                {
                    // 1. Standalone native executable (Zero dependencies, no Python needed)
                    psi.FileName = standaloneServer;
                    psi.Arguments = "54321";
                    psi.WorkingDirectory = appDir;
                }
                else
                {
                    // 2. Fallback to installed Python script
                    string backendScript = Path.Combine(workspaceDir, "backend", "server.py");
                    if (!File.Exists(backendScript))
                    {
                        backendScript = Path.Combine(appDir, "backend", "server.py");
                    }
                    string pythonExe = FindPythonExe();
                    psi.FileName = pythonExe;
                    psi.Arguments = string.Format("-u \"{0}\" 54321", backendScript);
                    psi.WorkingDirectory = workspaceDir;
                }

                psi.CreateNoWindow = true;
                psi.UseShellExecute = false;
                psi.WindowStyle = ProcessWindowStyle.Hidden;

                backendProcess = Process.Start(psi);

                // Fast poll up to 5 seconds (25 * 200ms)
                for (int i = 0; i < 25; i++)
                {
                    Thread.Sleep(200);
                    if (ApiClient.CheckHealth())
                    {
                        return true;
                    }

                    if (backendProcess != null && backendProcess.HasExited)
                    {
                        try
                        {
                            File.AppendAllText("error.log", string.Format("[{0}] Python backend exited immediately with code {1}.\n", DateTime.Now, backendProcess.ExitCode));
                        }
                        catch { }
                        break;
                    }
                }
            }
            catch (Exception ex)
            {
                try
                {
                    File.AppendAllText("error.log", string.Format("[{0}] Failed to launch Python backend: {1}\n", DateTime.Now, ex.Message));
                }
                catch { }
            }

            return ApiClient.CheckHealth();
        }

        private static string FindPythonExe()
        {
            string appDir = AppDomain.CurrentDomain.BaseDirectory;
            // 1. Embedded / local python folder
            string localPython = Path.Combine(appDir, "python", "python.exe");
            if (File.Exists(localPython)) return localPython;

            // 2. Check LocalAppData Programs\Python
            try
            {
                string localApp = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
                if (!string.IsNullOrEmpty(localApp))
                {
                    string pyDir = Path.Combine(localApp, "Programs", "Python");
                    if (Directory.Exists(pyDir))
                    {
                        var dirs = Directory.GetDirectories(pyDir, "Python*");
                        Array.Sort(dirs);
                        Array.Reverse(dirs); // newest version first
                        foreach (var d in dirs)
                        {
                            string p = Path.Combine(d, "python.exe");
                            if (File.Exists(p)) return p;
                        }
                    }
                }
            }
            catch { }

            // 3. Check Program Files
            try
            {
                string progFiles = Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles);
                if (!string.IsNullOrEmpty(progFiles))
                {
                    foreach (string v in new[] { "Python313", "Python312", "Python311", "Python310", "Python39", "Python38" })
                    {
                        string p = Path.Combine(progFiles, v, "python.exe");
                        if (File.Exists(p)) return p;
                    }
                }
            }
            catch { }

            // 4. Default to system PATH
            return "python.exe";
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
