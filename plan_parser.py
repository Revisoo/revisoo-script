import json
from datetime import date
from pathlib import Path
from typing import Optional


class PlanError(Exception):
    pass


def get_todays_segment(plan_path: str, today: Optional[date] = None) -> dict:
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
