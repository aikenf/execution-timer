#!/usr/bin/env python3
"""Record execution timestamps for cron job timing analysis."""

import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

LOG_FILE = Path(__file__).resolve().parents[2] / "logs" / "execution_log.json"


def scheduled_time_for(cron_expression: str, actual_time: datetime) -> datetime:
    """Return the most recent daily UTC cron occurrence at or before actual_time."""
    fields = cron_expression.split()
    if len(fields) != 5 or fields[2:] != ["*", "*", "*"]:
        raise ValueError(
            "Only daily UTC cron expressions in 'minute hour * * *' form are supported"
        )

    try:
        minute, hour = (int(value) for value in fields[:2])
    except ValueError as error:
        raise ValueError("Cron minute and hour must be numeric") from error

    if not 0 <= minute <= 59 or not 0 <= hour <= 23:
        raise ValueError("Cron minute and hour must be within their valid ranges")

    if actual_time.tzinfo is None or actual_time.utcoffset() is None:
        raise ValueError("actual_time must be timezone-aware")

    actual_time = actual_time.astimezone(timezone.utc)
    scheduled_time = actual_time.replace(
        hour=hour, minute=minute, second=0, microsecond=0
    )
    if scheduled_time > actual_time:
        scheduled_time -= timedelta(days=1)
    return scheduled_time


def create_execution_record(
    trigger: str, schedule_cron: str | None = None, actual_time: datetime | None = None
) -> dict:
    """Create a timestamp record and, for scheduled runs, calculate cron delay."""
    if actual_time is None:
        actual_time = datetime.now(timezone.utc)
    if actual_time.tzinfo is None or actual_time.utcoffset() is None:
        raise ValueError("actual_time must be timezone-aware")

    actual_time = actual_time.astimezone(timezone.utc)
    actual_timestamp = actual_time.timestamp()
    scheduled_time = None
    delay_seconds = None

    if trigger == "schedule":
        if not schedule_cron:
            raise ValueError("SCHEDULE_CRON is required for scheduled runs")
        scheduled_time = scheduled_time_for(schedule_cron, actual_time)
        delay_seconds = actual_timestamp - scheduled_time.timestamp()

    return {
        "unix_timestamp": actual_timestamp,
        "iso_timestamp": actual_time.isoformat(),
        "trigger": trigger,
        "scheduled_unix_timestamp": (
            scheduled_time.timestamp() if scheduled_time is not None else None
        ),
        "scheduled_iso_timestamp": (
            scheduled_time.isoformat() if scheduled_time is not None else None
        ),
        "delay_seconds": delay_seconds,
        "description": "Execution recorded",
    }


def append_timestamp(
    log_file: Path = LOG_FILE,
    trigger: str | None = None,
    schedule_cron: str | None = None,
    actual_time: datetime | None = None,
) -> None:
    """Append the current execution record to the JSON log."""
    event_name = os.environ.get("GITHUB_EVENT_NAME")
    if trigger is None:
        trigger = event_name or "local"
    if schedule_cron is None:
        schedule_cron = os.environ.get("SCHEDULE_CRON")

    execution_record = create_execution_record(
        trigger, schedule_cron=schedule_cron, actual_time=actual_time
    )
    log_file.parent.mkdir(parents=True, exist_ok=True)

    if log_file.exists():
        with log_file.open("r", encoding="utf-8") as f:
            log_data = json.load(f)
    else:
        log_data = {"executions": []}

    log_data["executions"].append(execution_record)

    with log_file.open("w", encoding="utf-8") as f:
        json.dump(log_data, f, indent=2)
        f.write("\n")

    message = f"Timestamp recorded: {execution_record['iso_timestamp']}"
    if execution_record["delay_seconds"] is not None:
        message += f" (delay: {execution_record['delay_seconds']} seconds)"
    print(message)


if __name__ == "__main__":
    append_timestamp()
