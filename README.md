# Revisoo Script

> Generate rich AI study notes from your syllabus and publish them automatically to your public Revisoo page - every day, no effort required.

**Live platform:** [tryrevisoo.vercel.app](https://tryrevisoo.vercel.app)

---

## How it works

You configure a study plan once. The script runs on a schedule, picks today's topic, calls the Groq or Gemini API to generate a detailed note (600+ words, real examples, structured sections), and pushes it to your public notes page. No browser, no copy-paste.

---

## Requirements

- Python 3.9+
- A free [Groq](https://console.groq.com/keys) or [Gemini](https://aistudio.google.com/apikey) API key
- A claimed username at [tryrevisoo.vercel.app/claim](https://tryrevisoo.vercel.app/claim)

---

## Setup

### 1. Claim your handle

Go to [tryrevisoo.vercel.app/claim](https://tryrevisoo.vercel.app/claim) and pick a username. This is your public identity - your notes will live at `/notes/your_username`.

### 2. Clone the repo

```bash
git clone https://github.com/Revisoo/revisoo-script.git
cd revisoo-script
```

No git? Download the ZIP from GitHub, unzip it, and open a terminal in that folder.

### 3. Install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate      # Mac / Linux
# .venv\Scripts\activate       # Windows

pip install -r requirements.txt
```

### 4. Configure

```bash
cp config.yaml.example config.yaml
```

Open `config.yaml` and fill in:

```yaml
username: your_username          # handle you claimed in step 1
api_provider: groq               # 'groq' or 'gemini'
groq_api_key: your_key_here     # get free key at console.groq.com/keys
```

Only fill in the key for the provider you chose. Leave the other blank.

**Getting a free API key:**
- **Groq** (recommended - fast, generous free tier): [console.groq.com/keys](https://console.groq.com/keys)
- **Gemini**: [aistudio.google.com/apikey](https://aistudio.google.com/apikey)

### 5. Create your study plan

Copy the example and edit it, or paste `study_plan_prompt.txt` into Claude/ChatGPT to generate one from your syllabus automatically.

```bash
cp study_plan.json.example study_plan.json
```

The format:

```json
{
  "syllabus_id": "system-design",
  "title": "System Design Fundamentals",
  "start_date": "2026-05-07",
  "weeks": [
    {
      "week_number": 1,
      "topics": [
        { "day": 1, "topic": "What is System Design?" },
        { "day": 2, "topic": "Load Balancing" },
        { "day": 3, "topic": "Caching" },
        { "day": 4, "topic": "Databases and Replication" },
        { "day": 5, "topic": "Message Queues" },
        { "day": 6, "topic": "CAP Theorem" }
      ]
    }
  ]
}
```

- `start_date` - today's date in `YYYY-MM-DD` format
- Day 7 is automatically a weekly review - no entry needed
- Add as many weeks as your course has

### 6. Run setup

```bash
python syllo.py init
```

Validates your config and installs the daily schedule (default: 9am, 2pm, 8pm - set in `schedule_slots`).

### 7. Test it

```bash
python syllo.py run
```

This generates today's note and pushes it to your page. Check it at `tryrevisoo.vercel.app/notes/your_username`.

---

## Commands

| Command | What it does |
|---|---|
| `python syllo.py init` | First-time setup - validates config, installs scheduler |
| `python syllo.py run` | Run today's note session manually |
| `python syllo.py schedule` | Reinstall the scheduler (after changing `schedule_slots`) |

---

## Updating

```bash
git pull origin main
pip install -r requirements.txt
```

---

## Troubleshooting

**"Config file not found"**
Run `cp config.yaml.example config.yaml` and make sure you're running commands from inside the `revisoo-script` folder.

**"User not found" on push**
Your username in `config.yaml` must exactly match the one you claimed at `/claim`.

**"Missing required config field"**
Open `config.yaml` and check that `username`, `api_provider`, and the matching API key are all filled in.

**Python not found / script won't start**
Make sure Python 3.9+ is installed and your virtual environment is active (`source .venv/bin/activate` on Mac/Linux, `.venv\Scripts\activate` on Windows).
