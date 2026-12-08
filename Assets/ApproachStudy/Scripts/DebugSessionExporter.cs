#if UNITY_ANDROID && DEVELOPMENT_BUILD && !UNITY_EDITOR
using System.IO;
using UnityEngine;

namespace ApproachStudy
{
    static class DebugSessionExporter
    {
        const string ExportDirectoryName = "ApproachStudyExport";

        public static string CopyExistingSessionsToPrivateStorage()
        {
            string sourceRoot = Path.Combine(Application.persistentDataPath, "ApproachStudy");
            if (!Directory.Exists(sourceRoot))
            {
                Debug.LogWarning($"[ApproachStudy] No session data folder found at {sourceRoot}");
            }
            else
            {
                string destinationRoot = Path.Combine(GetPrivateFilesDirectory(), ExportDirectoryName);
                string[] sessionDirectories = Directory.GetDirectories(sourceRoot);
                if (sessionDirectories.Length == 0)
                    Debug.LogWarning($"[ApproachStudy] No session folders found in {sourceRoot}");
                else
                {
                    Directory.CreateDirectory(destinationRoot);
                    foreach (string sourceSession in sessionDirectories)
                    {
                        string destinationSession = Path.Combine(destinationRoot, Path.GetFileName(sourceSession));
                        CopyDirectory(sourceSession, destinationSession);
                    }
                }
            }

            string privateRoot = Path.Combine(GetPrivateFilesDirectory(), ExportDirectoryName);
            if (Directory.Exists(privateRoot))
            {
                if (Directory.GetDirectories(privateRoot).Length > 0) return privateRoot;
            }

            return null;
        }

        static string GetPrivateFilesDirectory()
        {
            using (var player = new AndroidJavaClass("com.unity3d.player.UnityPlayer"))
            using (var activity = player.GetStatic<AndroidJavaObject>("currentActivity"))
            using (var files = activity.Call<AndroidJavaObject>("getFilesDir"))
                return files.Call<string>("getAbsolutePath");
        }

        static void CopyDirectory(string source, string destination)
        {
            Directory.CreateDirectory(destination);
            foreach (string file in Directory.GetFiles(source))
                File.Copy(file, Path.Combine(destination, Path.GetFileName(file)), overwrite: true);

            foreach (string directory in Directory.GetDirectories(source))
                CopyDirectory(directory, Path.Combine(destination, Path.GetFileName(directory)));
        }
    }
}
#endif
