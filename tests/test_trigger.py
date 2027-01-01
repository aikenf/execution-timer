import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

SCRIPT_DIRECTORY = Path(__file__).resolve().parents[1] / ".github" / "script"
sys.path.insert(0, str(SCRIPT_DIRECTORY))

from trigger import append_timestamp, create_execution_record, scheduled_time_for


class ScheduledTimeTests(unittest.TestCase):
    def test_calculates_delay_from_daily_schedule(self):
        actual_time = datetime(2027, 1, 1, 4, 15, 30, tzinfo=timezone.utc)

        record = create_execution_record(
            "schedule", "14 3 * * *", actual_time=actual_time
        )

        self.assertEqual(record["scheduled_iso_timestamp"], "2027-01-01T03:14:00+00:00")
        self.assertEqual(record["delay_seconds"], 3690)

    def test_uses_previous_day_when_start_is_before_daily_schedule(self):
        actual_time = datetime(2027, 1, 1, 3, 13, 59, tzinfo=timezone.utc)

        scheduled_time = scheduled_time_for("14 3 * * *", actual_time)

        self.assertEqual(scheduled_time.isoformat(), "2026-12-31T03:14:00+00:00")

    def test_rejects_non_daily_or_non_numeric_cron_expressions(self):
        actual_time = datetime(2027, 1, 1, 4, 15, tzinfo=timezone.utc)

        for cron_expression in ("14 3 * * 1", "*/5 3 * * *", "60 3 * * *"):
            with self.subTest(cron_expression=cron_expression):
                with self.assertRaises(ValueError):
                    scheduled_time_for(cron_expression, actual_time)

    def test_manual_run_has_no_scheduled_time_or_delay(self):
        actual_time = datetime(2027, 1, 1, 4, 15, tzinfo=timezone.utc)

        record = create_execution_record(
            "workflow_dispatch", actual_time=actual_time
        )

        self.assertIsNone(record["scheduled_unix_timestamp"])
        self.assertIsNone(record["scheduled_iso_timestamp"])
        self.assertIsNone(record["delay_seconds"])

    def test_schedule_requires_cron_expression(self):
        with self.assertRaisesRegex(ValueError, "SCHEDULE_CRON is required"):
            create_execution_record("schedule")

    def test_append_writes_scheduled_measurement_to_log(self):
        actual_time = datetime(2027, 1, 1, 4, 15, 30, tzinfo=timezone.utc)

        with tempfile.TemporaryDirectory() as directory:
            log_file = Path(directory) / "execution_log.json"
            append_timestamp(
                log_file=log_file,
                trigger="schedule",
                schedule_cron="14 3 * * *",
                actual_time=actual_time,
            )
            execution = json.loads(log_file.read_text(encoding="utf-8"))[
                "executions"
            ][0]

        self.assertEqual(execution["delay_seconds"], 3690)
        self.assertEqual(execution["trigger"], "schedule")

    def test_append_reads_schedule_from_workflow_environment(self):
        actual_time = datetime(2027, 1, 1, 4, 15, 30, tzinfo=timezone.utc)

        with tempfile.TemporaryDirectory() as directory:
            log_file = Path(directory) / "execution_log.json"
            with patch.dict(
                "os.environ",
                {
                    "GITHUB_EVENT_NAME": "schedule",
                    "SCHEDULE_CRON": "14 3 * * *",
                },
            ):
                append_timestamp(log_file=log_file, actual_time=actual_time)
            execution = json.loads(log_file.read_text(encoding="utf-8"))[
                "executions"
            ][0]

        self.assertEqual(execution["trigger"], "schedule")
        self.assertEqual(execution["delay_seconds"], 3690)


if __name__ == "__main__":
    unittest.main()
