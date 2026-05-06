import pytest
import yaml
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
