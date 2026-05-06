# Syllo Script

Local Python CLI for generating daily study notes via Claude.ai and pushing them to the Syllo platform.

## Setup

### 1. Clone and install dependencies

```bash
git clone <your-repo-url>
cd syllo-script
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Claim your username

Go to your Syllo instance at `/claim` and reserve your username.

### 3. Set up a Claude.ai conversation

1. Open [claude.ai](https://claude.ai) and start a **new conversation**
2. Tell Claude it will be your study notes assistant (e.g. "You'll help me generate daily study notes")
3. Copy the conversation URL from your browser (e.g. `https://claude.ai/chat/abc123`)

### 4. Configure

```bash
cp config.yaml.example config.yaml
# Edit config.yaml:
#   username: your_claimed_username
#   api_url: https://your-syllo-instance.com
#   claude_conversation_url: https://claude.ai/chat/abc123
#   study_plan_path: ./study_plan.json
#   notes_output_dir: ./notes
```

Set up your study plan:

```bash
cp study_plan.json.example study_plan.json
# Edit study_plan.json with your topics and start_date
```

Create the notes output directory:

```bash
mkdir notes
```

### 5. First-time setup (auto-scheduling)

```bash
python syllo.py init
```

This validates your config and installs cron entries (macOS/Linux) or Windows Task Scheduler tasks so the script runs automatically at your configured time slots — no further action needed.

### 6. Manual run (to test)

```bash
python syllo.py run
```

The script will:
1. Determine today's topic from your study plan
2. Build a prompt and copy it to your clipboard
3. Open your Claude conversation in the browser
4. Wait for you to paste the prompt, generate notes, and save the `.md` file to `notes_output_dir`
5. Automatically validate and push the note to the Syllo backend

## Commands

| Command | Description |
|---------|-------------|
| `python syllo.py init` | First-time setup: validate config + install scheduler |
| `python syllo.py run` | Run today's note session (3 retries on failure) |
| `python syllo.py schedule` | Re-install scheduler entries only |

## Study plan format

```json
{
  "syllabus_id": "cs101",
  "title": "Computer Science Fundamentals",
  "start_date": "2026-05-06",
  "weeks": [
    {
      "week_number": 1,
      "topics": [
        { "day": 1, "topic": "Binary Trees" },
        { "day": 2, "topic": "Graph Traversal" }
      ]
    }
  ]
}
```

Day 7 of each week is automatically a **weekly review** — no topic entry needed.

## Updating

```bash
git pull origin main
pip install -r requirements.txt
```
