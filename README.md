# Revisoo Script

Generates daily AI study notes and publishes them to [tryrevisoo.vercel.app](https://tryrevisoo.vercel.app). The script opens Claude.ai, helps you create notes, and pushes them to your public page automatically.

---

## What you need

- A Mac or Windows computer
- Python 3.10 or newer — [download here](https://www.python.org/downloads/)
- A free [Claude.ai](https://claude.ai) account (the free plan works)
- A claimed username on [tryrevisoo.vercel.app/claim](https://tryrevisoo.vercel.app/claim)

---

## Step 1 — Claim your username

Go to **[tryrevisoo.vercel.app/claim](https://tryrevisoo.vercel.app/claim)** and pick a handle. This is your public identity on the leaderboard and your notes page.

---

## Step 2 — Download the script

**Option A — Git (recommended if you have it):**
```bash
git clone https://github.com/Revisoo/revisoo-script.git
cd revisoo-script
```

**Option B — No git:** Download the ZIP from GitHub, unzip it, and open a terminal in that folder.

---

## Step 3 — Install dependencies

Open a terminal in the `revisoo-script` folder and run:

```bash
# Create a virtual environment
python3 -m venv .venv

# Activate it
source .venv/bin/activate        # Mac / Linux
.venv\Scripts\activate           # Windows

# Install packages
pip install -r requirements.txt
```

---

## Step 4 — Configure

```bash
cp config.yaml.example config.yaml
```

Open `config.yaml` in any text editor and fill in three things:

```yaml
username: your_username_here    # ← the handle you claimed in Step 1
api_provider: groq              # ← 'groq' or 'gemini'
groq_api_key: your_key_here    # ← paste your key here
```

**Getting a free API key:**

- **Groq** (recommended — fast and free): [console.groq.com/keys](https://console.groq.com/keys) → sign up → Create API Key
- **Gemini**: [aistudio.google.com/apikey](https://aistudio.google.com/apikey) → Create API Key

Only fill in the key for whichever provider you chose. Leave the other one blank.

Everything else (`study_plan_path`, `notes_output_dir`, `schedule_slots`) can stay as-is to start.

---

## Step 5 — Set up your study plan

**The easy way — let Claude generate it for you:**

1. Open `study_plan_prompt.txt` (included in this folder)
2. Fill in the three placeholders — your syllabus/topics, duration, and frequency
3. Paste the whole thing into [claude.ai](https://claude.ai)
4. Copy the JSON it gives you and save it as `study_plan.json` in this folder

That's it. Claude will distribute your topics across weeks in a logical order.

**Or do it manually:**

```bash
cp study_plan.json.example study_plan.json
```

Then open `study_plan.json` and edit it. The format looks like this:

```json
{
  "syllabus_id": "cs101",
  "title": "Computer Science Fundamentals",
  "start_date": "2026-05-07",
  "weeks": [
    {
      "week_number": 1,
      "topics": [
        { "day": 1, "topic": "Binary Trees" },
        { "day": 2, "topic": "Graph Traversal" },
        { "day": 3, "topic": "Dynamic Programming" },
        { "day": 4, "topic": "Hash Tables" },
        { "day": 5, "topic": "Sorting Algorithms" },
        { "day": 6, "topic": "Recursion" }
      ]
    }
  ]
}
```

- `start_date` — today's date in `YYYY-MM-DD` format
- Day 7 of each week is automatically a **weekly review** — no entry needed
- Add as many weeks as your course has

---

## Step 6 — Create the notes folder

```bash
mkdir notes
```

---

## Step 7 — First-time setup

```bash
python syllo.py init
```

This validates your config and installs a scheduler so the script runs automatically at the times set in `schedule_slots` (default: 9am, 2pm, 8pm).

---

## Step 8 — Test a manual run

```bash
python syllo.py run
```

The script will:
1. Figure out today's topic from your study plan
2. Load context from your previously generated notes
3. Call the AI API (Groq or Gemini) and generate your notes automatically
4. Save the note to the `notes/` folder
5. Push it to your public page at `tryrevisoo.vercel.app/notes/your_username`

No browser, no copy-paste — fully automatic.

---

## Commands

| Command | What it does |
|---------|-------------|
| `python syllo.py init` | First-time setup — validates config and installs the scheduler |
| `python syllo.py run` | Run today's note session manually |
| `python syllo.py schedule` | Re-install the scheduler (run after changing `schedule_slots`) |

---

## Updating

```bash
git pull origin main
pip install -r requirements.txt
```

---

## Troubleshooting

**"Config file not found"** — Make sure you ran `cp config.yaml.example config.yaml` and are running the command from inside the `revisoo-script` folder.

**"Missing required config field"** — Open `config.yaml` and check that `username` and `claude_conversation_url` are filled in (not left as the placeholder text).

**"No .md file found"** — After Claude generates your notes, save the file into the `notes/` folder inside the `revisoo-script` directory. The script looks there for files modified in the last 2 hours.

**Script won't start / Python not found** — Make sure Python 3.10+ is installed and your virtual environment is activated (`source .venv/bin/activate` on Mac/Linux).
