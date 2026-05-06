import webbrowser
import pyperclip
from pathlib import Path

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
    print(
        "\n✓ Prompt copied to clipboard.\n"
        f"✓ Opening your Claude conversation: {conversation_url}\n"
        "  Paste the prompt (Cmd+V / Ctrl+V) and generate your notes.\n"
        "  When done, save the note as a .md file and press Enter to continue."
    )
    input()
