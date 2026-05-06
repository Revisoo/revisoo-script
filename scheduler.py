import subprocess
import sys
import shutil
from pathlib import Path


def _get_script_path() -> str:
    return str(Path(__file__).parent / "syllo.py")


def _get_python_path() -> str:
    return sys.executable


def setup_cron(slots: list) -> None:
    script = _get_script_path()
    python = _get_python_path()

    result = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
    existing = result.stdout if result.returncode == 0 else ""

    new_lines = []
    for slot in slots:
        hour, minute = slot.split(":")
        cron_line = f"{minute} {hour} * * * {python} {script} run >> /tmp/syllo.log 2>&1"
        if cron_line not in existing:
            new_lines.append(cron_line)

    if not new_lines:
        print("Cron entries already configured.")
        return

    new_crontab = existing.rstrip("\n") + "\n" + "\n".join(new_lines) + "\n"
    proc = subprocess.run(["crontab", "-"], input=new_crontab, text=True)
    if proc.returncode != 0:
        print("Failed to write crontab. Run `crontab -e` and add the lines manually.")
        return
    print(f"✓ Added {len(new_lines)} cron entries for slots: {slots}")


def setup_windows(slots: list) -> None:
    script = _get_script_path()
    python = _get_python_path()

    for slot in slots:
        name = f"Syllo_{slot.replace(':', '')}"
        cmd = [
            "schtasks", "/create", "/tn", name,
            "/tr", f'"{python}" "{script}" run',
            "/sc", "daily",
            "/st", slot,
            "/f",
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✓ Scheduled task created: {name} at {slot}")
        else:
            print(f"✗ Failed to create task {name}: {result.stderr}")


def setup(slots: list) -> None:
    if sys.platform == "win32":
        setup_windows(slots)
    elif shutil.which("crontab"):
        setup_cron(slots)
    else:
        print("Could not detect scheduler. Set up the following command to run at your preferred times:")
        print(f"  {sys.executable} {_get_script_path()} run")
