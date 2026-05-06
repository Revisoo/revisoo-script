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
