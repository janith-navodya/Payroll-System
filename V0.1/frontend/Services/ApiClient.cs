using System;
using System.Collections.Generic;
using System.IO;
using System.Net;
using System.Text;
using System.Web.Script.Serialization;

namespace PayrollManagement.Services
{
    public static class ApiClient
    {
        private static string BaseUrl = "http://127.0.0.1:54321";
        private static JavaScriptSerializer serializer = new JavaScriptSerializer() { MaxJsonLength = int.MaxValue };

        public static void SetBaseUrl(string url)
        {
            BaseUrl = url.TrimEnd('/');
        }

        public static bool CheckHealth()
        {
            try
            {
                var req = (HttpWebRequest)WebRequest.Create(BaseUrl + "/api/health");
                req.Proxy = null;
                req.Method = "GET";
                req.Timeout = 2000;
                using (var resp = (HttpWebResponse)req.GetResponse())
                {
                    return resp.StatusCode == HttpStatusCode.OK;
                }
            }
            catch
            {
                return false;
            }
        }

        public static Dictionary<string, object> Get(string endpoint)
        {
            try
            {
                var req = (HttpWebRequest)WebRequest.Create(BaseUrl + endpoint);
                req.Proxy = null;
                req.Method = "GET";
                req.Timeout = 15000;
                using (var resp = (HttpWebResponse)req.GetResponse())
                using (var reader = new StreamReader(resp.GetResponseStream(), Encoding.UTF8))
                {
                    string json = reader.ReadToEnd();
                    return serializer.Deserialize<Dictionary<string, object>>(json);
                }
            }
            catch (WebException wex)
            {
                return ExtractError(wex);
            }
            catch (Exception ex)
            {
                var err = new Dictionary<string, object>();
                err["success"] = false;
                err["message"] = ex.Message;
                return err;
            }
        }

        public static Dictionary<string, object> Post(string endpoint, object data)
        {
            return SendWithBody("POST", endpoint, data);
        }

        public static Dictionary<string, object> Put(string endpoint, object data)
        {
            return SendWithBody("PUT", endpoint, data);
        }

        public static Dictionary<string, object> Delete(string endpoint)
        {
            try
            {
                var req = (HttpWebRequest)WebRequest.Create(BaseUrl + endpoint);
                req.Proxy = null;
                req.Method = "DELETE";
                req.Timeout = 15000;
                using (var resp = (HttpWebResponse)req.GetResponse())
                using (var reader = new StreamReader(resp.GetResponseStream(), Encoding.UTF8))
                {
                    string json = reader.ReadToEnd();
                    return serializer.Deserialize<Dictionary<string, object>>(json);
                }
            }
            catch (WebException wex)
            {
                return ExtractError(wex);
            }
            catch (Exception ex)
            {
                var err = new Dictionary<string, object>();
                err["success"] = false;
                err["message"] = ex.Message;
                return err;
            }
        }

        private static Dictionary<string, object> SendWithBody(string method, string endpoint, object data)
        {
            try
            {
                var req = (HttpWebRequest)WebRequest.Create(BaseUrl + endpoint);
                req.Proxy = null;
                req.Method = method;
                req.ContentType = "application/json; charset=utf-8";
                req.Timeout = 20000;

                string jsonBody = serializer.Serialize(data);
                byte[] bytes = Encoding.UTF8.GetBytes(jsonBody);
                req.ContentLength = bytes.Length;

                using (var stream = req.GetRequestStream())
                {
                    stream.Write(bytes, 0, bytes.Length);
                }

                using (var resp = (HttpWebResponse)req.GetResponse())
                using (var reader = new StreamReader(resp.GetResponseStream(), Encoding.UTF8))
                {
                    string respJson = reader.ReadToEnd();
                    return serializer.Deserialize<Dictionary<string, object>>(respJson);
                }
            }
            catch (WebException wex)
            {
                return ExtractError(wex);
            }
            catch (Exception ex)
            {
                var err = new Dictionary<string, object>();
                err["success"] = false;
                err["message"] = ex.Message;
                return err;
            }
        }

        private static Dictionary<string, object> ExtractError(WebException wex)
        {
            var err = new Dictionary<string, object>();
            err["success"] = false;
            if (wex.Response != null)
            {
                try
                {
                    using (var reader = new StreamReader(wex.Response.GetResponseStream(), Encoding.UTF8))
                    {
                        string body = reader.ReadToEnd();
                        var parsed = serializer.Deserialize<Dictionary<string, object>>(body);
                        if (parsed != null) return parsed;
                    }
                }
                catch { }
            }
            err["message"] = wex.Message;
            return err;
        }
    }
}
