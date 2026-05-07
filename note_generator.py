import json
from datetime import datetime, timezone
from pathlib import Path

import frontmatter

SYSTEM_PROMPT = """You are an expert tutor writing rich, in-depth study notes that a student will actually want to read and learn from.

Your notes must be LONG and DETAILED — minimum 600 words. A student should finish reading and feel like they genuinely understand the topic, not just have a list of definitions.

Structure every note like this:
1. **Opening hook** — start with a real-world scenario, analogy, or question that makes the topic immediately concrete and interesting. No "In this note we will cover..." — just dive in.
2. **Core concept explained** — explain the concept in plain language first, then build up to technical depth. Use the "explain it simply, then properly" approach.
3. **Real-world examples** — at least 2-3 specific, concrete examples. Not "for example, a database" — give named systems, actual companies, actual problems. (e.g. "When Twitter needed to handle 6,000 tweets per second...")
4. **How it actually works** — go deeper. If there are components, explain each one. If there are trade-offs, explain the WHY behind each decision, not just what the trade-offs are.
5. **Common mistakes / misconceptions** — what do people get wrong about this? What would a junior engineer do wrong that a senior engineer wouldn't?
6. **Key Takeaways** — 4-6 punchy, specific bullet points. Not generic ("scalability is important") — specific ("horizontally scaling stateless services is cheap; scaling stateful services like databases is hard and expensive").

Rules:
- Use Markdown properly: ##, ###, **bold** for terms, `code` for technical terms, > blockquotes for important callouts
- Write like a knowledgeable friend explaining something over coffee — smart but not dry
- If a previous topic is relevant, explicitly reference and build on it
- Output ONLY the Markdown body starting with the ## heading — no preamble
"""


def _load_previous_notes(notes_dir: str, limit: int = 5) -> list[dict]:
    notes_path = Path(notes_dir)
    if not notes_path.exists():
        return []

    notes = []
    md_files = sorted(notes_path.glob("*.md"), key=lambda f: f.stat().st_mtime)
    for path in md_files[-limit:]:
        try:
            post = frontmatter.load(str(path))
            notes.append({
                "topic": post.metadata.get("topic", path.stem),
                "week": post.metadata.get("week_number"),
                "day": post.metadata.get("day_number"),
                "content": post.content[:2000],  # cap per note to stay within context
            })
        except Exception:
            continue
    return notes


def _build_user_message(segment: dict, plan: dict, previous_notes: list[dict]) -> str:
    parts = []

    parts.append("## Study Plan\n```json\n" + json.dumps({
        "title": plan.get("title"),
        "syllabus_id": plan.get("syllabus_id"),
        "weeks": plan.get("weeks"),
    }, indent=2) + "\n```")

    if previous_notes:
        parts.append("## Previously Covered Notes\n")
        for n in previous_notes:
            label = f"Week {n['week']}, Day {n['day']}" if n['day'] else f"Week {n['week']} Review"
            parts.append(f"### {n['topic']} ({label})\n{n['content']}\n")

    if segment["note_type"] == "weekly":
        parts.append(
            f"## Today's Task\n"
            f"Generate a **weekly review note** for Week {segment['week']}.\n"
            f"Topics covered this week: {segment.get('topics_list', '')}"
        )
    else:
        parts.append(
            f"## Today's Task\n"
            f"Generate study notes for: **{segment['topic']}**\n"
            f"(Week {segment['week']}, Day {segment['day']})"
        )

    return "\n\n".join(parts)


def _build_note_file(content: str, segment: dict, username: str) -> str:
    metadata = {
        "username": username,
        "syllabus_id": segment["syllabus_id"],
        "topic": segment["topic"],
        "week_number": segment["week"],
        "day_number": segment.get("day"),
        "note_type": segment["note_type"],
        "generation_timestamp": datetime.now(timezone.utc).isoformat(),
    }
    post = frontmatter.Post(content, **metadata)
    return frontmatter.dumps(post)


def _save_note(note_text: str, notes_dir: str, segment: dict) -> str:
    notes_path = Path(notes_dir)
    notes_path.mkdir(parents=True, exist_ok=True)

    import re
    slug = re.sub(r"[^a-z0-9-]", "", segment["topic"].lower().replace(" ", "-"))[:40]
    filename = f"w{segment['week']:02d}-d{segment.get('day') or 'r'}-{slug}.md"
    file_path = notes_path / filename

    file_path.write_text(note_text)
    return str(file_path)


def generate_note(segment: dict, plan: dict, username: str, notes_dir: str, provider: str, api_key: str) -> str:
    previous_notes = _load_previous_notes(notes_dir)
    user_message = _build_user_message(segment, plan, previous_notes)

    print(f"  Generating notes via {provider}…")

    if provider == "groq":
        content = _call_groq(api_key, user_message)
    elif provider == "gemini":
        content = _call_gemini(api_key, user_message)
    else:
        raise ValueError(f"Unknown provider: {provider}. Use 'groq' or 'gemini'.")

    note_text = _build_note_file(content, segment, username)
    note_path = _save_note(note_text, notes_dir, segment)
    return note_path


def _call_groq(api_key: str, user_message: str) -> str:
    from groq import Groq
    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        temperature=0.7,
        max_tokens=4096,
    )
    return response.choices[0].message.content.strip()


def _call_gemini(api_key: str, user_message: str) -> str:
    import google.generativeai as genai
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        system_instruction=SYSTEM_PROMPT,
    )
    response = model.generate_content(user_message)
    return response.text.strip()
