import platform
import subprocess
import time
import webbrowser
from pathlib import Path

import pyperclip

TEMPLATE_PATH = Path(__file__).parent / "prompt_template.txt"
WEEKLY_SEPARATOR = "---WEEKLY_REVIEW_TEMPLATE---"


def _load_template(note_type: str) -> str:
    raw = TEMPLATE_PATH.read_text()
    if note_type == "weekly":
        parts = raw.split(WEEKLY_SEPARATOR)
        return parts[1].strip() if len(parts) > 1 else raw
    return raw.split(WEEKLY_SEPARATOR)[0].strip()


def build_prompt(segment: dict, username: str) -> str:
    template = _load_template(segment["note_type"])
    return template.format(
        day=segment.get("day", ""),
        week=segment["week"],
        topic=segment["topic"],
        username=username,
        syllabus_id=segment["syllabus_id"],
        topics_list=segment.get("topics_list", ""),
    )


def launch(conversation_url: str, prompt: str) -> None:
    pyperclip.copy(prompt)
    webbrowser.open(conversation_url)

    system = platform.system()
    if system == "Darwin":
        # Give Chrome a moment to open and focus the tab
        time.sleep(4)
        _mac_paste()
    else:
        print(
            "\n✓ Prompt copied to clipboard.\n"
            "  Paste it into Claude (Ctrl+V) and generate your notes.\n"
            "  When done, save the .md file to the notes/ folder, then press Enter here."
        )

    print(
        "\n  Claude is ready — press Enter in the chat to generate your notes.\n"
        "  When done, save the .md file to the notes/ folder, then press Enter here to continue."
    )
    input()


def _mac_paste() -> None:
    script = """
    tell application "Google Chrome"
        activate
    end tell
    delay 0.5
    tell application "System Events"
        keystroke "v" using command down
    end tell
    """
    result = subprocess.run(["osascript", "-e", script], capture_output=True)
    if result.returncode != 0:
        print("  (Auto-paste failed — paste manually with Cmd+V)")
