# Execution Timer

[![Record Execution Timestamp](https://github.com/aikenf/execution-timer/actions/workflows/create-timestamp.yml/badge.svg)](https://github.com/aikenf/execution-timer/actions/workflows/create-timestamp.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)

Execution Timer records when a scheduled GitHub Actions workflow actually runs. Its execution history can be used to inspect timing over time and is stored in the repository as JSON.

> **What this measures:** the time the logging script runs. It does not currently calculate the delay from the scheduled cron time.

## How it works

The `Record Execution Timestamp` workflow runs daily at **03:14 UTC** and can also be started manually from the [Actions page](https://github.com/aikenf/execution-timer/actions/workflows/create-timestamp.yml). GitHub Actions cron schedules are best-effort, so a scheduled run may start later than requested.

For each run, `.github/script/trigger.py` appends an entry to [`logs/execution_log.json`](logs/execution_log.json) with:

| Field | Description |
| --- | --- |
| `unix_timestamp` | Unix time in seconds, including fractional seconds |
| `iso_timestamp` | ISO 8601 timestamp in UTC |
| `description` | Short description of the recorded execution |

The workflow commits the updated log to `main`. No third-party Python packages are required; the workflow uses Python 3.12.

## Run it manually

1. Open **Actions → Record Execution Timestamp**.
2. Select **Run workflow**.
3. After the workflow succeeds, inspect the latest entry in [`logs/execution_log.json`](logs/execution_log.json).

To run the logger locally from the repository root:

```bash
python .github/script/trigger.py
```

This changes the tracked log file. Review the diff before committing it.

## Project layout

```text
.github/
  script/trigger.py                 # Appends one UTC execution record
  workflows/create-timestamp.yml   # Daily schedule and manual workflow
logs/execution_log.json            # Recorded execution history
```

## Improvements to consider

- **Measure actual schedule delay:** record the scheduled time as well as the observed start time, then calculate and report the difference. The current data only supports observing execution times.
- **Harden log updates:** validate the existing JSON before appending and write updates atomically to avoid leaving a corrupt or partially written history.
- **Avoid a growing commit log:** the workflow reads and rewrites the complete JSON file and creates a commit for every run. For a long-running history, consider a database, artifact storage, or periodic archival.
- **Add a readable dashboard:** the repository has no HTML/CSS/JavaScript dashboard source. A small GitHub Pages view could summarize run count, recent execution times, and delay trends, with clear UTC labels and a mobile-friendly chart/table.
- **Add focused automated tests:** verify the JSON schema, timestamp format, and behavior when the history file is missing or malformed.

See [Code and UI improvement notes](docs/IMPROVEMENTS.md) for details and suggested priorities.

## License

This project is licensed under the [Apache License 2.0](LICENSE).
