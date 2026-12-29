"""Launch the user's installed Pic2Sheet without importing the repo or installing packages."""

import argparse
import os
import shutil
import subprocess
import sysconfig
from pathlib import Path


def installed_cli() -> Path | None:
    if os.name != "nt":
        return None
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Pic2Sheet") as key:
            location, _ = winreg.QueryValueEx(key, "InstallDir")
        candidate = Path(location) / "engine" / "pic2sheet.exe"
        return candidate if candidate.is_file() else None
    except OSError:
        return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Pic2Sheet WorkBuddy launcher")
    parser.add_argument("--cli", default=os.environ.get("PIC2SHEET_CLI"))
    parser.add_argument("--input", required=True)
    parser.add_argument("--template", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    exe = "pic2sheet.exe" if os.name == "nt" else "pic2sheet"
    local = Path(sysconfig.get_path("scripts")) / exe
    cli = args.cli or installed_cli() or (local if local.is_file() else shutil.which(exe))
    if not cli or not Path(cli).is_file():
        parser.error("Pic2Sheet 0.1 CLI not found. Set --cli to the installed executable path.")
    command = [
        str(Path(cli).resolve()),
        "run",
        "--input",
        args.input,
        "--template",
        args.template,
        "--output",
        args.output,
        "--json",
    ]
    try:
        return subprocess.run(command, check=False).returncode
    except OSError as exc:
        parser.error(f"Cannot launch Pic2Sheet: {exc}")


if __name__ == "__main__":
    raise SystemExit(main())
