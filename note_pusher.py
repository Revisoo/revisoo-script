from datetime import datetime, timezone, timedelta

import frontmatter
import requests
from pathlib import Path

REQUIRED_FRONTMATTER = ["username", "syllabus_id", "topic", "week_number", "note_type", "generation_timestamp"]


class NoteError(Exception):
    pass


def validate_note(note_path: str) -> dict:
    path = Path(note_path)
    if not path.exists():
        raise NoteError(f"Note file not found: {note_path}")

    post = frontmatter.load(str(path))
    missing = [f for f in REQUIRED_FRONTMATTER if f not in post.metadata]
    if missing:
        raise NoteError(f"Note is missing frontmatter fields: {missing}. Check your note has valid YAML frontmatter.")

    return dict(post.metadata)


def push_note(note_path: str, api_url: str) -> dict:
    meta = validate_note(note_path)

    post = frontmatter.load(note_path)

    payload = {
        "username": meta["username"],
        "syllabus_id": meta["syllabus_id"],
        "topic": meta["topic"],
        "week_number": int(meta["week_number"]),
        "day_number": meta.get("day_number"),
        "note_type": meta["note_type"],
        "content": post.content,
        "valid_until": (datetime.now(timezone.utc) + timedelta(days=1)).isoformat(),
    }

    try:
        response = requests.post(f"{api_url}/api/v1/notes", json=payload, timeout=15)
        response.raise_for_status()
    except requests.HTTPError:
        try:
            detail = response.json().get("detail", response.text)
        except Exception:
            detail = response.text or f"HTTP {response.status_code}"
        raise NoteError(f"Backend rejected the note: {detail}")
    except requests.RequestException as e:
        raise NoteError(f"Could not reach backend: {e}")

    try:
        return response.json()
    except Exception:
        return {}
