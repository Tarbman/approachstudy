import argparse
from datetime import datetime
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile


PACKAGE = "com.DefaultCompany.MixedRealityTemplate"
EXPORT_DIRECTORY = "ApproachStudyExport"
DEVICE_DESTINATION = "/storage/emulated/0/Download/"


def main():
    parser = argparse.ArgumentParser(
        description="Export Quest study sessions from an app profile to this computer and profile 0."
    )
    parser.add_argument(
        "--user-id",
        default="10",
        help="Android user ID that ran the app (default: 10; check with adb shell am get-current-user)",
    )
    args = parser.parse_args()

    adb = shutil.which("adb")
    if adb is None:
        parser.error("adb was not found. Install Android platform-tools and add adb to PATH.")

    state = subprocess.run([adb, "get-state"], capture_output=True, text=True)
    if state.returncode != 0:
        parser.error("No ADB device is ready. Connect and authorize the Quest, then try again.")

    desktop = Path.home() / "Desktop"
    output_directory = desktop if desktop.is_dir() else Path.home()
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    archive = output_directory / f"{EXPORT_DIRECTORY}-user{args.user_id}-{timestamp}.tar"
    partial_archive = archive.with_suffix(archive.suffix + ".partial")

    command = [
        adb,
        "exec-out",
        "run-as",
        PACKAGE,
        "--user",
        args.user_id,
        "tar",
        "-C",
        "files",
        "-cf",
        "-",
        EXPORT_DIRECTORY,
    ]

    try:
        with partial_archive.open("wb") as output:
            result = subprocess.run(command, stdout=output)
        if result.returncode != 0:
            raise RuntimeError(
                f"Could not read the app export for profile {args.user_id}. "
                "Open the Development Build on that profile first."
            )

        with tarfile.open(partial_archive, mode="r:") as exported:
            members = exported.getmembers()
            if not any(member.name.startswith(EXPORT_DIRECTORY + "/") for member in members):
                raise RuntimeError("The export archive contains no session files.")

        partial_archive.replace(archive)
        subprocess.run(
            [adb, "push", str(archive), DEVICE_DESTINATION],
            check=True,
        )
    except (OSError, RuntimeError, tarfile.TarError, subprocess.CalledProcessError) as error:
        partial_archive.unlink(missing_ok=True)
        print(f"Export failed: {error}", file=sys.stderr)
        return 1

    print(f"Saved on this computer: {archive}")
    print(f"Copied to profile 0 Downloads: {DEVICE_DESTINATION}{archive.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
