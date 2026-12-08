# Exporting Approach Study logs from a Quest

This guide explains how to retrieve session logs when the study ran under a
secondary Quest profile and Android prevents normal file browsers from opening
the app's `Android/data` folder.

## What you need

- The Quest connected to the computer by USB, with USB debugging authorized.
- Android SDK Platform-Tools installed and `adb` available in the terminal.
- Python 3 available (`python3` on macOS, `py` on Windows).
- The Approach Study project, including `Tools/export-quest-sessions.py`.
- A Development Build of the app installed for the Quest profile that ran the study.

The app's Android package ID is `com.DefaultCompany.MixedRealityTemplate`.
If your build uses a different package ID, update `PACKAGE` near the top of
`Tools/export-quest-sessions.py` to match it.

## Initial app setup

A Development Build containing the export helper copies existing session
folders from Unity's persistent data folder into the app's private
`ApproachStudyExport` folder when the app opens. The current project source
also refreshes this copy after a session ends. It does not automatically delete
sessions: both the original logs and private copies remain until manually
removed or the app's data is cleared. Monitor available headset storage.
Computer and SideQuest archives are separate copies and are not automatically
deleted. No new trial is needed to copy or export sessions already saved on
the headset.

To install a newer build while preserving existing logs:

1. In Unity, select the Android build profile and enable **Development Build**.
2. Keep the same Android package ID and signing key as the installed app.
3. Build an APK and install it as an update for the profile that ran the study:

   ```text
   adb install --user 10 -r path/to/approach-study.apk
   ```

   Replace `10` with the profile's Android user ID. Do not uninstall the
   existing app or clear its data. If Android reports a signature or update
   error, stop; do not uninstall to work around it.
4. Open the updated app once while logged into that Quest profile. Do not start
   a trial just to export existing sessions.

## Find the profile ID

With the Quest connected and authorized, run:

```text
adb shell am get-current-user
```

The output is the active profile's numeric user ID. For example, `10`.
To list all Quest profiles:

```text
adb shell pm list users
```

Use the ID for the profile that ran the study, not necessarily profile `0`.

## Export logs to the computer and SideQuest

From a terminal, change to the project folder and run the matching command.
Keep the Quest connected and the Development Build open in the study profile.

macOS:

```text
python3 Tools/export-quest-sessions.py --user-id 10
```

Windows:

```text
py Tools/export-quest-sessions.py --user-id 10
```

Replace `10` with the profile ID found above. The script:

1. Reads `ApproachStudyExport` from the app's private storage using `adb run-as`.
2. Validates the archive and saves a timestamped `.tar` archive on the
   computer's Desktop (or home folder if there is no Desktop folder).
3. Pushes a copy to profile `0`'s `Download` folder, where SideQuest's file
   browser can access it.

The transfer is local over USB; the script does not use a cloud service. The
archive contains folders for each exported session, including `trials.csv`,
`samples.csv`, `events.csv`, and `session.txt`.

The app does not automatically remove old sessions. If your group needs a
retention policy, delete archived copies manually according to that policy.
Clearing the app's data removes the app's on-device data, so export any
sessions you need first.

To export from a different project checkout, copy the script there or run it
from the current project folder so its relative path is available. If Python
or ADB is not found, install Python 3 or Android Platform-Tools and ensure the
command is on `PATH`.

## Troubleshooting

- **`adb` says no device:** reconnect the Quest, allow USB debugging in the
  headset, and verify `adb devices` lists it as `device`.
- **App export folder is missing or empty:** confirm the app is installed and
  opened in the profile that ran the study. The export helper is included only
  in an Android Development Build.
- **`run-as` says package not debuggable:** the installed build is not a
  Development Build. Install an update that is a Development Build, with the
  same package ID and signing key; do not uninstall the existing app.
- **The archive is created but not visible in SideQuest:** refresh SideQuest's
  file view and open profile `0`'s `Download` folder. The original session
  data remains in the profile that ran the study.
- **A different profile was used:** pass its user ID with `--user-id`. Profile
  IDs are device-specific and can change.

## Data files

- `trials.csv`: one summary row per trial.
- `samples.csv`: head and character positions and motion measurements at each
  sample during trials.
- `events.csv`: timestamped session and trial events.
- `session.txt`: participant, order, study settings, and device information.
