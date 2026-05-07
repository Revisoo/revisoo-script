import yaml
from pathlib import Path

API_URL = "https://revisoo-app-production.up.railway.app"

REQUIRED_FIELDS = ["username", "api_provider", "study_plan_path", "notes_output_dir", "schedule_slots"]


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

    config["api_url"] = API_URL

    provider = config.get("api_provider", "").lower()
    if provider not in ("groq", "gemini"):
        raise ConfigError("api_provider must be 'groq' or 'gemini'.")

    key_field = f"{provider}_api_key"
    if not config.get(key_field):
        raise ConfigError(f"Missing '{key_field}' in config for provider '{provider}'.")

    return config
