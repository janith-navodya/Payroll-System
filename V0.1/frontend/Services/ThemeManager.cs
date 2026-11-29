using System;
using System.IO;
using System.Windows;
using System.Windows.Media;

namespace PayrollManagement.Services
{
    public static class ThemeManager
    {
        private static bool _isDarkMode = true;
        public static bool IsDarkMode
        {
            get { return _isDarkMode; }
            private set { _isDarkMode = value; }
        }

        public static event Action ThemeChanged;

        private static string ThemeConfigPath
        {
            get
            {
                string folder = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "SriLankanPayroll");
                if (!Directory.Exists(folder))
                {
                    Directory.CreateDirectory(folder);
                }
                return Path.Combine(folder, "theme.cfg");
            }
        }

        public static void Initialize()
        {
            try
            {
                if (File.Exists(ThemeConfigPath))
                {
                    string txt = File.ReadAllText(ThemeConfigPath).Trim().ToLowerInvariant();
                    IsDarkMode = txt != "light";
                }
            }
            catch { }

            ApplyTheme(IsDarkMode);
        }

        public static void ToggleTheme()
        {
            ApplyTheme(!IsDarkMode);
            try
            {
                File.WriteAllText(ThemeConfigPath, IsDarkMode ? "dark" : "light");
            }
            catch { }
        }

        public static void ApplyTheme(bool dark)
        {
            IsDarkMode = dark;
            var res = Application.Current != null ? Application.Current.Resources : null;
            if (res == null) return;

            if (dark)
            {
                // Dark Theme Palette (Executive Dark Slate)
                SetBrush(res, "BackgroundBrush", Color.FromRgb(15, 23, 42));       // #0F172A
                SetBrush(res, "CardBrush", Color.FromRgb(30, 41, 59));            // #1E293B
                SetBrush(res, "CardSubtleBrush", Color.FromRgb(22, 32, 50));      // #162032
                SetBrush(res, "SidebarBrush", Color.FromRgb(11, 17, 32));         // #0B1120
                SetBrush(res, "SidebarHoverBrush", Color.FromRgb(30, 41, 59));    // #1E293B
                SetBrush(res, "TextMainBrush", Color.FromRgb(248, 250, 252));     // #F8FAFC
                SetBrush(res, "TextSecondaryBrush", Color.FromRgb(148, 163, 184));// #94A3B8
                SetBrush(res, "BorderBrush", Color.FromRgb(51, 65, 85));          // #334155
                SetBrush(res, "InputBgBrush", Color.FromRgb(15, 23, 42));         // #0F172A
                SetBrush(res, "PopupBgBrush", Color.FromRgb(30, 41, 59));         // #1E293B
                SetBrush(res, "PopupBorderBrush", Color.FromRgb(71, 85, 105));    // #475569
                SetBrush(res, "ItemHoverBrush", Color.FromRgb(37, 99, 235));      // #2563EB
                SetBrush(res, "DataGridRowBrush", Color.FromRgb(30, 41, 59));
                SetBrush(res, "DataGridAltRowBrush", Color.FromRgb(22, 32, 50));
                SetBrush(res, "DataGridHeaderBrush", Color.FromRgb(15, 23, 42));
                SetBrush(res, "ScrollbarThumbBrush", Color.FromRgb(71, 85, 105));
                SetBrush(res, "ScrollbarTrackBrush", Color.FromRgb(15, 23, 42));
            }
            else
            {
                // Light Theme Palette
                SetBrush(res, "BackgroundBrush", Color.FromRgb(245, 247, 251));   // #F5F7FB
                SetBrush(res, "CardBrush", Color.FromRgb(255, 255, 255));         // #FFFFFF
                SetBrush(res, "CardSubtleBrush", Color.FromRgb(248, 250, 252));   // #F8FAFC
                SetBrush(res, "SidebarBrush", Color.FromRgb(23, 37, 84));         // #172554
                SetBrush(res, "SidebarHoverBrush", Color.FromRgb(30, 58, 138));   // #1E3A8A
                SetBrush(res, "TextMainBrush", Color.FromRgb(30, 41, 59));        // #1E293B
                SetBrush(res, "TextSecondaryBrush", Color.FromRgb(100, 116, 139));// #64748B
                SetBrush(res, "BorderBrush", Color.FromRgb(226, 232, 240));       // #E2E8F0
                SetBrush(res, "InputBgBrush", Color.FromRgb(255, 255, 255));      // #FFFFFF
                SetBrush(res, "PopupBgBrush", Color.FromRgb(255, 255, 255));      // #FFFFFF
                SetBrush(res, "PopupBorderBrush", Color.FromRgb(203, 213, 225));  // #CBD5E1
                SetBrush(res, "ItemHoverBrush", Color.FromRgb(219, 234, 254));    // #DBEAFE
                SetBrush(res, "DataGridRowBrush", Color.FromRgb(255, 255, 255));
                SetBrush(res, "DataGridAltRowBrush", Color.FromRgb(248, 250, 252));
                SetBrush(res, "DataGridHeaderBrush", Color.FromRgb(241, 245, 249));
                SetBrush(res, "ScrollbarThumbBrush", Color.FromRgb(203, 213, 225));
                SetBrush(res, "ScrollbarTrackBrush", Color.FromRgb(241, 245, 249));
            }

            Action handler = ThemeChanged;
            if (handler != null)
            {
                handler();
            }
        }

        private static void SetBrush(ResourceDictionary res, string key, Color color)
        {
            if (res.Contains(key))
            {
                var brush = res[key] as SolidColorBrush;
                if (brush != null && !brush.IsFrozen)
                {
                    brush.Color = color;
                    return;
                }
            }
            res[key] = new SolidColorBrush(color);
        }
    }
}
