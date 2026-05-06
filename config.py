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
