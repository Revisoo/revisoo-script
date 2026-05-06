# Syllo Script Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the local Python script users run on their machine to generate daily study notes via Claude.ai and push them to the Syllo backend.

**Architecture:** Single CLI entrypoint (`syllo.py`) that orchestrates: config loading → study plan parsing → prompt construction → browser launch (into the user's saved Claude.ai conversation) → note file reading → backend push. Each concern is its own module. Retry logic wraps the browser launch + push sequence (3 attempts per configured time slot). Interactive scheduler setup wires cron (macOS/Linux) or Task Scheduler (Windows) on first run.

**Tech Stack:** Python 3.11, PyYAML, python-frontmatter, requests, click (CLI), pytest

---

## File Map

- `syllo.py` — CLI entrypoint, orchestrates the daily run
- `config.py` — loads and validates `config.yaml`
- `plan_parser.py` — reads `study_plan.json`, returns today's segment
- `browser_launcher.py` — constructs prompt, copies to clipboard, opens Claude.ai conversation URL
- `note_pusher.py` — reads `.md` file, validates frontmatter, POSTs to backend
- `scheduler.py` — interactive cron/Task Scheduler setup
- `prompt_template.txt` — daily note generation prompt template (versioned)
- `config.yaml.example` — template for users to copy and fill in
- `study_plan.json.example` — example study plan structure
- `requirements.txt`
- `tests/test_plan_parser.py`
- `tests/test_note_pusher.py`
- `tests/test_config.py`
- `tests/conftest.py`
- `README.md`

---

## Task 1: Repo Scaffold

**Files:**
- Create: all directories and shell files

- [ ] **Step 1: Create directory structure**

```bash
cd "/Users/aryan/Desktop/PASSIVE LEARNER/syllo-script"
mkdir -p tests docs/superpowers/plans
touch syllo.py config.py plan_parser.py browser_launcher.py note_pusher.py scheduler.py
touch tests/__init__.py tests/conftest.py tests/test_plan_parser.py tests/test_note_pusher.py tests/test_config.py
```

- [ ] **Step 2: Write `requirements.txt`**

```
pyyaml==6.0.1
python-frontmatter==1.1.0
requests==2.31.0
click==8.1.7
pyperclip==1.8.2
pytest==8.2.0
pytest-mock==3.14.0
```

- [ ] **Step 3: Write `config.yaml.example`**

```yaml
# Syllo Script Configuration
# Copy this file to config.yaml and fill in your values.

username: your_username_here
api_url: https://your-syllo-instance.com
claude_conversation_url: https://claude.ai/chat/paste-your-conversation-url-here
study_plan_path: ./study_plan.json
notes_output_dir: ./notes

# Time slots when the script will attempt to run (24h format)
# The script retries up to 3 times per slot before marking it failed.
schedule_slots:
  - "09:00"
  - "14:00"
  - "20:00"
```

- [ ] **Step 4: Write `study_plan.json.example`**

```json
{
  "syllabus_id": "cs101",
  "title": "Computer Science Fundamentals",
  "weeks": [
    {
      "week_number": 1,
      "topics": [
        { "day": 1, "topic": "Binary Trees" },
        { "day": 2, "topic": "Graph Traversal" },
        { "day": 3, "topic": "Dynamic Programming" },
        { "day": 4, "topic": "Sorting Algorithms" },
        { "day": 5, "topic": "Hash Maps" },
        { "day": 6, "topic": "Recursion" }
      ]
    }
  ],
  "start_date": "2026-05-06"
}
```

- [ ] **Step 5: Write `prompt_template.txt`**

```
Today is day {day} of week {week}.

Topic: {topic}

Please generate structured Markdown study notes for this topic. Include:
- A clear introduction and key concepts
- Worked examples where applicable
- A summary of important points
- Any common pitfalls or misconceptions

Format the notes with proper Markdown headings, bullet points, and code blocks where relevant.
Add YAML frontmatter at the top with these exact fields:
---
username: {username}
syllabus_id: {syllabus_id}
topic: {topic}
week_number: {week}
day_number: {day}
note_type: daily
generation_timestamp: (today's ISO timestamp)
---
```

- [ ] **Step 6: Write weekly review variant in prompt_template.txt** (append)

```
---WEEKLY_REVIEW_TEMPLATE---
Week {week} is complete. Please generate a weekly review note covering all topics from this week:

Topics covered: {topics_list}

Include:
- A summary of each topic
- Connections and patterns between topics
- Key takeaways from the week
- Areas that may need further review

YAML frontmatter:
---
username: {username}
syllabus_id: {syllabus_id}
topic: Week {week} Review
week_number: {week}
day_number:
note_type: weekly
generation_timestamp: (today's ISO timestamp)
---
```

- [ ] **Step 7: Initialise git and dev branch**

```bash
cd "/Users/aryan/Desktop/PASSIVE LEARNER/syllo-script"
git init
git add .
git commit -m "chore: initial repo scaffold"
git checkout -b dev
```

---

## Task 2: Config Loader

**Files:**
- Create: `config.py`
- Create: `tests/test_config.py`

- [ ] **Step 1: Write failing tests — `tests/test_config.py`**

```python
import pytest
import yaml
import os
from pathlib import Path

def write_config(tmp_path: Path, data: dict) -> Path:
    config_file = tmp_path / "config.yaml"
    config_file.write_text(yaml.dump(data))
    return config_file

def test_load_valid_config(tmp_path):
    from config import load_config
    cfg_path = write_config(tmp_path, {
        "username": "testuser",
        "api_url": "http://localhost:8000",
        "claude_conversation_url": "https://claude.ai/chat/abc123",
        "study_plan_path": "./study_plan.json",
        "notes_output_dir": "./notes",
        "schedule_slots": ["09:00", "14:00"],
    })
    config = load_config(str(cfg_path))
    assert config["username"] == "testuser"
    assert config["api_url"] == "http://localhost:8000"
    assert len(config["schedule_slots"]) == 2

def test_missing_required_field(tmp_path):
    from config import load_config, ConfigError
    cfg_path = write_config(tmp_path, {"api_url": "http://localhost:8000"})
    with pytest.raises(ConfigError, match="username"):
        load_config(str(cfg_path))

def test_config_file_not_found():
    from config import load_config, ConfigError
    with pytest.raises(ConfigError, match="not found"):
        load_config("/nonexistent/config.yaml")
```

- [ ] **Step 2: Run tests to confirm they fail**

```bash
cd "/Users/aryan/Desktop/PASSIVE LEARNER/syllo-script"
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest tests/test_config.py -v
```

Expected: ImportError (config.py is empty)

- [ ] **Step 3: Write `config.py`**

```python
import yaml
from pathlib import Path

REQUIRED_FIELDS = ["username", "api_url", "claude_conversation_url", "study_plan_path", "notes_output_dir", "schedule_slots"]

class ConfigError(Exception):
    pass

def load_config(path: str = "config.yaml") -> dict:
    config_path = Path(path)
    if not config_path.exists():
        raise ConfigError(f"Config file not found: {path}. Copy config.yaml.example to config.yaml and fill in your values.")

    with open(config_path) as f:
        config = yaml.safe_load(f)

    for field in REQUIRED_FIELDS:
        if field not in config or not config[field]:
            raise ConfigError(f"Missing required config field: '{field}'")

    return config
```

- [ ] **Step 4: Run tests**

```bash
pytest tests/test_config.py -v
```

Expected: 3 tests PASS

- [ ] **Step 5: Commit**

```bash
git add config.py tests/test_config.py
git commit -m "feat(script): add config loader with validation"
```

---

## Task 3: Study Plan Parser

**Files:**
- Create: `plan_parser.py`
- Create: `tests/test_plan_parser.py`

- [ ] **Step 1: Write failing tests — `tests/test_plan_parser.py`**

```python
import json
import pytest
from pathlib import Path
from datetime import date

SAMPLE_PLAN = {
    "syllabus_id": "cs101",
    "title": "CS Fundamentals",
    "start_date": "2026-05-06",
    "weeks": [
        {
            "week_number": 1,
            "topics": [
                {"day": 1, "topic": "Binary Trees"},
                {"day": 2, "topic": "Graph Traversal"},
                {"day": 3, "topic": "Dynamic Programming"},
                {"day": 4, "topic": "Sorting Algorithms"},
                {"day": 5, "topic": "Hash Maps"},
                {"day": 6, "topic": "Recursion"},
            ]
        }
    ]
}

@pytest.fixture
def plan_file(tmp_path):
    p = tmp_path / "study_plan.json"
    p.write_text(json.dumps(SAMPLE_PLAN))
    return str(p)

def test_returns_day1_segment(plan_file):
    from plan_parser import get_todays_segment
    segment = get_todays_segment(plan_file, today=date(2026, 5, 6))
    assert segment["topic"] == "Binary Trees"
    assert segment["day"] == 1
    assert segment["week"] == 1
    assert segment["note_type"] == "daily"

def test_returns_day6_segment(plan_file):
    from plan_parser import get_todays_segment
    segment = get_todays_segment(plan_file, today=date(2026, 5, 11))
    assert segment["topic"] == "Recursion"
    assert segment["day"] == 6

def test_day7_returns_weekly_review(plan_file):
    from plan_parser import get_todays_segment
    segment = get_todays_segment(plan_file, today=date(2026, 5, 12))
    assert segment["note_type"] == "weekly"
    assert segment["day"] is None
    assert "topics_list" in segment

def test_raises_when_beyond_plan(plan_file):
    from plan_parser import PlanError, get_todays_segment
    with pytest.raises(PlanError, match="beyond"):
        get_todays_segment(plan_file, today=date(2026, 6, 1))
```

- [ ] **Step 2: Run tests to confirm they fail**

```bash
pytest tests/test_plan_parser.py -v
```

Expected: ImportError

- [ ] **Step 3: Write `plan_parser.py`**

```python
import json
from datetime import date
from pathlib import Path

class PlanError(Exception):
    pass

def get_todays_segment(plan_path: str, today: date | None = None) -> dict:
    if today is None:
        today = date.today()

    path = Path(plan_path)
    if not path.exists():
        raise PlanError(f"Study plan not found: {plan_path}")

    with open(path) as f:
        plan = json.load(f)

    start = date.fromisoformat(plan["start_date"])
    delta = (today - start).days  # 0-indexed

    DAYS_PER_WEEK = 7
    week_index = delta // DAYS_PER_WEEK
    day_in_week = delta % DAYS_PER_WEEK  # 0-5 = daily, 6 = review

    if week_index >= len(plan["weeks"]):
        raise PlanError(f"Today is beyond the study plan ({today}). Plan ended after week {len(plan['weeks'])}.")

    week = plan["weeks"][week_index]
    week_number = week["week_number"]
    syllabus_id = plan["syllabus_id"]

    if day_in_week == 6:
        topics_list = ", ".join(t["topic"] for t in week["topics"])
        return {
            "note_type": "weekly",
            "week": week_number,
            "day": None,
            "topic": f"Week {week_number} Review",
            "topics_list": topics_list,
            "syllabus_id": syllabus_id,
        }

    topic_entry = week["topics"][day_in_week]
    return {
        "note_type": "daily",
        "week": week_number,
        "day": topic_entry["day"],
        "topic": topic_entry["topic"],
        "syllabus_id": syllabus_id,
    }
```

- [ ] **Step 4: Run tests**

```bash
pytest tests/test_plan_parser.py -v
```

Expected: 4 tests PASS

- [ ] **Step 5: Commit**

```bash
git add plan_parser.py tests/test_plan_parser.py
git commit -m "feat(script): add study plan parser with weekly review logic"
```

---

## Task 4: Browser Launcher

**Files:**
- Create: `browser_launcher.py`

- [ ] **Step 1: Write `browser_launcher.py`**

```python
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
```

- [ ] **Step 2: Manual smoke test**

```bash
python -c "
from plan_parser import get_todays_segment
from browser_launcher import build_prompt
import json, tempfile, os
plan = {'syllabus_id':'cs101','title':'Test','start_date':'2026-05-06','weeks':[{'week_number':1,'topics':[{'day':1,'topic':'Binary Trees'}]}]}
with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f:
    json.dump(plan, f); fname = f.name
seg = get_todays_segment(fname)
print(build_prompt(seg, 'testuser'))
os.unlink(fname)
"
```

Expected: prompt text printed with `Binary Trees` substituted in, no errors.

- [ ] **Step 3: Commit**

```bash
git add browser_launcher.py
git commit -m "feat(script): add browser launcher with prompt template injection"
```

---

## Task 5: Note Pusher

**Files:**
- Create: `note_pusher.py`
- Create: `tests/test_note_pusher.py`

- [ ] **Step 1: Write failing tests — `tests/test_note_pusher.py`**

```python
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
```

- [ ] **Step 2: Install requests-mock for tests**

```bash
pip install requests-mock
echo "requests-mock==1.12.1" >> requirements.txt
```

- [ ] **Step 3: Run tests to confirm they fail**

```bash
pytest tests/test_note_pusher.py -v
```

Expected: ImportError

- [ ] **Step 4: Write `note_pusher.py`**

```python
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

    with open(note_path) as f:
        content = f.read()

    payload = {
        "username": meta["username"],
        "syllabus_id": meta["syllabus_id"],
        "topic": meta["topic"],
        "week_number": int(meta["week_number"]),
        "day_number": meta.get("day_number"),
        "note_type": meta["note_type"],
        "content": content,
    }

    try:
        response = requests.post(f"{api_url}/api/v1/notes", json=payload, timeout=15)
        response.raise_for_status()
    except requests.HTTPError:
        detail = response.json().get("detail", response.text)
        raise NoteError(f"Backend rejected the note: {detail}")
    except requests.RequestException as e:
        raise NoteError(f"Could not reach backend: {e}")

    return response.json()
```

- [ ] **Step 5: Run tests**

```bash
pytest tests/test_note_pusher.py -v
```

Expected: 4 tests PASS

- [ ] **Step 6: Commit**

```bash
git add note_pusher.py tests/test_note_pusher.py requirements.txt
git commit -m "feat(script): add note pusher with frontmatter validation"
```

---

## Task 6: Interactive Scheduler

**Files:**
- Create: `scheduler.py`

- [ ] **Step 1: Write `scheduler.py`**

```python
import subprocess
import sys
import shutil
from pathlib import Path

def _get_script_path() -> str:
    return str(Path(__file__).parent / "syllo.py")

def _get_python_path() -> str:
    return sys.executable

def setup_cron(slots: list[str]) -> None:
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

def setup_windows(slots: list[str]) -> None:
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

def setup(slots: list[str]) -> None:
    if sys.platform == "win32":
        setup_windows(slots)
    elif shutil.which("crontab"):
        setup_cron(slots)
    else:
        print("Could not detect scheduler. Set up the following command to run at your preferred times:")
        print(f"  {sys.executable} {_get_script_path()} run")
```

- [ ] **Step 2: Commit**

```bash
git add scheduler.py
git commit -m "feat(script): add interactive scheduler for cron and Windows Task Scheduler"
```

---

## Task 7: Main Entrypoint + Retry Logic

**Files:**
- Create: `syllo.py`

- [ ] **Step 1: Write `syllo.py`**

```python
import sys
import time
import click
from pathlib import Path

from config import load_config, ConfigError
from plan_parser import get_todays_segment, PlanError
from browser_launcher import build_prompt, launch
from note_pusher import push_note, NoteError
from scheduler import setup

CONFIG_PATH = "config.yaml"
MAX_RETRIES = 3
RETRY_DELAY_SECONDS = 30

def _find_note_file(notes_dir: str, segment: dict) -> str | None:
    notes_path = Path(notes_dir)
    if not notes_path.exists():
        return None
    # look for any .md file modified in the last 2 hours
    import time as _time
    candidates = sorted(
        [f for f in notes_path.glob("*.md") if _time.time() - f.stat().st_mtime < 7200],
        key=lambda f: f.stat().st_mtime,
        reverse=True,
    )
    return str(candidates[0]) if candidates else None

@click.group()
def cli():
    pass

@cli.command()
@click.option("--config", default=CONFIG_PATH, help="Path to config.yaml")
def run(config: str):
    """Run today's study note session."""
    try:
        cfg = load_config(config)
    except ConfigError as e:
        click.echo(f"Config error: {e}", err=True)
        sys.exit(1)

    try:
        segment = get_todays_segment(cfg["study_plan_path"])
    except PlanError as e:
        click.echo(f"Plan error: {e}", err=True)
        sys.exit(1)

    click.echo(f"\n📚 Today: {segment['topic']} (Week {segment['week']}, {'Day ' + str(segment['day']) if segment['day'] else 'Weekly Review'})")

    for attempt in range(1, MAX_RETRIES + 1):
        click.echo(f"\nAttempt {attempt}/{MAX_RETRIES}")
        try:
            prompt = build_prompt(segment, cfg["username"])
            launch(cfg["claude_conversation_url"], prompt)

            note_path = _find_note_file(cfg["notes_output_dir"], segment)
            if not note_path:
                click.echo("No .md file found in notes directory. Save your note there and try again.")
                if attempt < MAX_RETRIES:
                    time.sleep(RETRY_DELAY_SECONDS)
                continue

            result = push_note(note_path, cfg["api_url"])
            click.echo(f"\n✓ Note pushed successfully!")
            click.echo(f"  View at: {cfg['api_url'].rstrip('/')}/notes/{cfg['username']}")
            click.echo(f"  Valid until: {result['valid_until']}")
            sys.exit(0)

        except NoteError as e:
            click.echo(f"Note error: {e}", err=True)
            if attempt < MAX_RETRIES:
                click.echo(f"Retrying in {RETRY_DELAY_SECONDS}s…")
                time.sleep(RETRY_DELAY_SECONDS)

    click.echo(f"\n✗ All {MAX_RETRIES} attempts failed for this slot.", err=True)
    sys.exit(1)

@cli.command()
@click.option("--config", default=CONFIG_PATH)
def schedule(config: str):
    """Set up automatic scheduling (cron / Task Scheduler)."""
    try:
        cfg = load_config(config)
    except ConfigError as e:
        click.echo(f"Config error: {e}", err=True)
        sys.exit(1)

    slots = cfg.get("schedule_slots", ["09:00"])
    click.echo(f"Setting up schedule for slots: {slots}")
    setup(slots)

@cli.command()
@click.option("--config", default=CONFIG_PATH)
def init(config: str):
    """First-time setup: validate config and schedule."""
    click.echo("Syllo first-time setup")
    try:
        cfg = load_config(config)
        click.echo(f"✓ Config loaded. Username: {cfg['username']}")
    except ConfigError as e:
        click.echo(f"✗ Config error: {e}")
        sys.exit(1)

    click.echo("\nSetting up schedule…")
    setup(cfg.get("schedule_slots", ["09:00"]))
    click.echo("\n✓ Setup complete. Run `python syllo.py run` to test a manual run.")

if __name__ == "__main__":
    cli()
```

- [ ] **Step 2: Manual smoke test (no network)**

```bash
python syllo.py --help
```

Expected output:
```
Usage: syllo.py [OPTIONS] COMMAND [ARGS]...

Options:
  --help  Show this message and exit.

Commands:
  init      First-time setup: validate config and schedule.
  run       Run today's study note session.
  schedule  Set up automatic scheduling (cron / Task Scheduler).
```

- [ ] **Step 3: Run full test suite**

```bash
pytest tests/ -v
```

Expected: all tests PASS

- [ ] **Step 4: Commit**

```bash
git add syllo.py
git commit -m "feat(script): add main CLI entrypoint with retry logic"
```

---

## Task 8: README

**Files:**
- Create: `README.md`

- [ ] **Step 1: Write `README.md`**

```markdown
# Syllo Script

Local Python script for generating daily study notes via Claude.ai and pushing them to the Syllo platform.

## Setup

### 1. Clone and install dependencies

\```bash
git clone https://github.com/your-org/syllo-script.git
cd syllo-script
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
\```

### 2. Claim your username

Go to [your Syllo instance]/claim and reserve your username.

### 3. Set up your study plan

1. Copy the starter prompt from [your Syllo instance]/docs/system-prompt (or from `syllo-app` repo: `docs/system-prompt.md`)
2. Paste it into a **new Claude.ai conversation**
3. Claude will acknowledge your study plan setup
4. Copy the conversation URL from your browser (e.g. `https://claude.ai/chat/abc123`)

### 4. Configure

\```bash
cp config.yaml.example config.yaml
# Edit config.yaml:
#   username: your_claimed_username
#   api_url: https://your-syllo-instance.com
#   claude_conversation_url: https://claude.ai/chat/abc123
#   study_plan_path: ./study_plan.json
#   notes_output_dir: ./notes
\```

Also copy the study plan:
\```bash
cp study_plan.json.example study_plan.json
# Edit study_plan.json with your actual topics and start date
\```

### 5. First-time setup

\```bash
python syllo.py init
\```

This validates your config and sets up automatic scheduling (cron on macOS/Linux, Task Scheduler on Windows).

### 6. Manual run (to test)

\```bash
python syllo.py run
\```

The script will:
1. Open your Claude conversation in the browser
2. Copy today's prompt to your clipboard — paste it in Claude
3. Generate and save your note as a `.md` file in `notes_output_dir`
4. Push the note to the Syllo backend automatically

## Updating the prompt template

Pull the latest version of the script to get updated prompt templates:
\```bash
git pull origin main
\```
```

- [ ] **Step 2: Commit**

```bash
git add README.md
git commit -m "docs: add setup README for syllo-script"
```

---

## Task 9: Merge dev → main, tag v0.1.0

- [ ] **Step 1: Run full test suite one final time**

```bash
pytest tests/ -v
```

Expected: all tests PASS

- [ ] **Step 2: Merge and tag**

```bash
git checkout main
git merge dev --no-ff -m "release: v0.1.0 — initial syllo-script"
git tag v0.1.0
```

- [ ] **Step 3: Verify**

```bash
git log --oneline -5
git tag
```

Expected: `v0.1.0` in tag list
