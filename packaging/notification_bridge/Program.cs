using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Threading.Tasks;
using System.Web.Script.Serialization;
using System.Windows.Forms;
using Windows.UI.Notifications;
using Windows.UI.Notifications.Management;

internal static class Program
{
    private sealed class Request
    {
        public string command { get; set; }
        public string[] apps { get; set; }
    }

    [STAThread]
    private static void Main()
    {
        Console.InputEncoding = Encoding.UTF8;
        Console.OutputEncoding = new UTF8Encoding(false);
        if (!Console.IsInputRedirected || !Console.IsOutputRedirected)
        {
            MessageBox.Show("모루 설정에서 알림 마중을 켜 주세요.", "모루 알림 마중");
            return;
        }
        using (var window = new Form { Text = "모루 알림 마중", Width = 330, Height = 110 })
        {
            window.Controls.Add(new Label {
                Dock = DockStyle.Fill, Padding = new System.Windows.Forms.Padding(14),
                Text = "Windows 알림 접근 권한을 확인하고 있어요."
            });
            // Creating a handle installs the Windows Forms synchronization context.
            var handle = window.Handle;
            window.BeginInvoke(new Action(async () =>
            {
                try { await Serve(window); }
                finally { Application.ExitThread(); }
            }));
            Application.Run();
        }
    }

    private static async Task Serve(Form window)
    {
        var json = new JavaScriptSerializer();
        var seen = new HashSet<string>();
        var seeded = false;
        string line;
        while ((line = await Task.Run(() => Console.ReadLine())) != null)
        {
            try
            {
                var request = json.Deserialize<Request>(line);
                var listener = UserNotificationListener.Current;
                var access = listener.GetAccessStatus();
                if (request.command == "permission" && access == UserNotificationListenerAccessStatus.Unspecified)
                {
                    window.Show();
                    window.Activate();
                    try { access = await Await(listener.RequestAccessAsync()); }
                    finally { window.Hide(); }
                }
                if (access != UserNotificationListenerAccessStatus.Allowed)
                {
                    seeded = false;
                    seen.Clear();
                    Write(json, new { status = access == UserNotificationListenerAccessStatus.Denied ? "denied" : "needed" });
                    continue;
                }
                var selected = new HashSet<string>(request.apps ?? new string[0], StringComparer.Ordinal);
                var current = new HashSet<string>();
                var apps = new Dictionary<string, string>();
                var notices = new List<object>();
                var rows = await Await(listener.GetNotificationsAsync(NotificationKinds.Toast));
                foreach (var row in rows.OrderBy(item => item.CreationTime))
                {
                    try
                    {
                        var appId = row.AppInfo.AppUserModelId;
                        if (String.IsNullOrWhiteSpace(appId))
                            continue;
                        var appName = row.AppInfo.DisplayInfo.DisplayName;
                        if (String.IsNullOrWhiteSpace(appName))
                            appName = appId;
                        apps[appId] = appName;
                        var key = appId + "/" + row.Id + "/" + row.CreationTime.UtcTicks;
                        if (!current.Add(key) || !seeded || seen.Contains(key) || !selected.Contains(appId))
                            continue;
                        var binding = row.Notification.Visual.GetBinding(KnownNotificationBindings.ToastGeneric);
                        var body = binding == null ? "" : String.Join("\n", binding.GetTextElements()
                            .Select(item => item.Text).Where(value => !String.IsNullOrWhiteSpace(value)));
                        notices.Add(new { id = appId, name = appName, text = Limit(
                            String.IsNullOrWhiteSpace(body) ? "새 알림이 왔어요." : body, 260) });
                    }
                    catch (System.Runtime.InteropServices.COMException)
                    {
                        // Windows can withdraw an individual toast during an enumeration.
                    }
                }
                seen = current;
                seeded = true;
                Write(json, new { status = "allowed", apps = apps, notices = notices });
            }
            catch (Exception)
            {
                Write(json, new { status = "error" });
            }
        }
    }

    // The Framework projection references the unified SDK WinMD. Resolve its
    // task adapter at runtime when compiling against Windows' split WinMDs.
    private static Task<T> Await<T>(Windows.Foundation.IAsyncOperation<T> operation)
    {
        var methods = Type.GetType("System.WindowsRuntimeSystemExtensions, System.Runtime.WindowsRuntime, "
            + "Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089", true);
        var adapter = methods.GetMethods().Single(method => method.Name == "AsTask" && method.IsGenericMethodDefinition
            && method.GetParameters().Length == 1 && method.GetParameters()[0].ParameterType.Name == "IAsyncOperation`1");
        return (Task<T>)adapter.MakeGenericMethod(typeof(T)).Invoke(null, new object[] { operation });
    }

    private static string Limit(string value, int length)
    {
        if (value.Length <= length)
            return value;
        return value.Substring(0, Char.IsHighSurrogate(value[length - 1]) ? length - 1 : length) + "…";
    }

    private static void Write(JavaScriptSerializer json, object value)
    {
        Console.WriteLine(json.Serialize(value));
        Console.Out.Flush();
    }
}
