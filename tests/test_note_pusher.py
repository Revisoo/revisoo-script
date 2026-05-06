import pytest
from pathlib import Path

VALID_NOTE = """---
username: testuser
syllabus_id: cs101
topic: Binary Trees
week_number: 1
day_number: 1
note_type: daily
generation_timestamp: 2026-05-06T09:00:00Z
---

# Binary Trees

A binary tree has nodes and at most two children per node.
Used in search, heap structures, and expression parsing.
"""

MISSING_FRONTMATTER_NOTE = """# Binary Trees

No frontmatter here.
"""


def test_validate_frontmatter_valid(tmp_path):
    from note_pusher import validate_note
    note_file = tmp_path / "note.md"
    note_file.write_text(VALID_NOTE)
    meta = validate_note(str(note_file))
    assert meta["username"] == "testuser"
    assert meta["topic"] == "Binary Trees"


def test_validate_frontmatter_missing(tmp_path):
    from note_pusher import validate_note, NoteError
    note_file = tmp_path / "note.md"
    note_file.write_text(MISSING_FRONTMATTER_NOTE)
    with pytest.raises(NoteError, match="frontmatter"):
        validate_note(str(note_file))


def test_push_note_calls_api(tmp_path, requests_mock):
    from note_pusher import push_note
    note_file = tmp_path / "note.md"
    note_file.write_text(VALID_NOTE)
    requests_mock.post("http://localhost:8000/api/v1/notes", json={"note_id": "abc", "valid_until": "2026-05-07T09:00:00Z"})
    result = push_note(str(note_file), api_url="http://localhost:8000")
    assert result["note_id"] == "abc"


def test_push_note_server_error(tmp_path, requests_mock):
    from note_pusher import push_note, NoteError
    note_file = tmp_path / "note.md"
    note_file.write_text(VALID_NOTE)
    requests_mock.post("http://localhost:8000/api/v1/notes", status_code=404, json={"detail": "Username not found"})
    with pytest.raises(NoteError, match="Username not found"):
        push_note(str(note_file), api_url="http://localhost:8000")
