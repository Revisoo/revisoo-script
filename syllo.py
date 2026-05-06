import sys
import time
import click
from pathlib import Path
from typing import Optional

from config import load_config, ConfigError
from plan_parser import get_todays_segment, PlanError
from browser_launcher import build_prompt, launch
from note_pusher import push_note, NoteError
from scheduler import setup

CONFIG_PATH = "config.yaml"
MAX_RETRIES = 3
RETRY_DELAY_SECONDS = 30


def _find_note_file(notes_dir: str) -> Optional[str]:
    notes_path = Path(notes_dir)
    if not notes_path.exists():
        return None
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

    day_label = f"Day {segment['day']}" if segment["day"] else "Weekly Review"
    click.echo(f"\n📚 Today: {segment['topic']} (Week {segment['week']}, {day_label})")

    for attempt in range(1, MAX_RETRIES + 1):
        click.echo(f"\nAttempt {attempt}/{MAX_RETRIES}")
        try:
            prompt = build_prompt(segment, cfg["username"])
            launch(cfg["claude_conversation_url"], prompt)

            note_path = _find_note_file(cfg["notes_output_dir"])
            if not note_path:
                click.echo("No .md file found in notes directory. Save your note there and try again.")
                if attempt < MAX_RETRIES:
                    time.sleep(RETRY_DELAY_SECONDS)
                continue

            result = push_note(note_path, cfg["api_url"])
            click.echo(f"\n✓ Note pushed successfully!")
            click.echo(f"  View at: {cfg['api_url'].rstrip('/')}/notes/{cfg['username']}")
            if "valid_until" in result:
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
