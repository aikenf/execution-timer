# Execution Timer

[![Record Execution Timestamp](https://github.com/aikenf/execution-timer/actions/workflows/create-timestamp.yml/badge.svg)](https://github.com/aikenf/execution-timer/actions/workflows/create-timestamp.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)

Execution Timer records when a scheduled GitHub Actions workflow actually runs and measures how far that start time is from the scheduled cron occurrence. Its execution history is stored in the repository as JSON.

> **Measurement scope:** delay is measured when the logging script starts, not when the workflow finishes. GitHub Actions cron schedules are best-effort and may be delayed.

## How it works

The `Record Execution Timestamp` workflow runs daily at **03:14 UTC** and can also be started manually from the [Actions page](https://github.com/aikenf/execution-timer/actions/workflows/create-timestamp.yml). GitHub Actions cron schedules are best-effort, so a scheduled run may start later than requested.

For each run, `.github/script/trigger.py` appends an entry to [`logs/execution_log.json`](logs/execution_log.json) with:

| Field | Description |
| --- | --- |
| `unix_timestamp` | Observed script start time as Unix seconds, including fractional seconds |
| `iso_timestamp` | Observed script start time as an ISO 8601 UTC timestamp |
| `trigger` | `schedule`, `workflow_dispatch`, or `local` |
| `scheduled_unix_timestamp` | Intended schedule occurrence as Unix seconds; `null` for non-scheduled runs |
| `scheduled_iso_timestamp` | Intended schedule occurrence as an ISO 8601 UTC timestamp; `null` for non-scheduled runs |
| `delay_seconds` | Observed start minus scheduled time in seconds; `null` for non-scheduled runs |
| `description` | Short description of the recorded execution |

For scheduled runs, the intended occurrence is derived from the workflow's numeric daily UTC cron expression (`minute hour * * *`). Manual and local runs have no scheduled timestamp or delay. Existing records are retained as-is and do not have the new fields.

The workflow commits the updated log to `main`. No third-party Python packages are required; the workflow uses Python 3.12.

See [`CHANGELOG.md`](CHANGELOG.md) for release history and upcoming changes.

### Measurement caveat

GitHub's schedule event provides the cron expression, not an exact scheduled timestamp. The logger therefore uses the most recent matching daily occurrence at or before its start time. If a scheduled run is delayed by more than 24 hours, the intended occurrence may be ambiguous. Delay also includes Actions queue/setup time before the script starts.

## Run it manually

1. Open **Actions → Record Execution Timestamp**.
2. Select **Run workflow**.
3. After the workflow succeeds, inspect the latest entry in [`logs/execution_log.json`](logs/execution_log.json).

To run the logger locally from the repository root:

```bash
python .github/script/trigger.py
```

This changes the tracked log file. Review the diff before committing it.

## COBOL examples

The `scripts/` directory contains a Hello, World program and a prime-number
checker. With GnuCOBOL installed, compile and run either program from the
repository root:

```bash
cobc -x -o /tmp/hello_world scripts/hello_world.cob
/tmp/hello_world

cobc -x -o /tmp/prime_calculator scripts/prime_calculator.cob
/tmp/prime_calculator
```

## Project layout

```text
.github/
  script/trigger.py                 # Appends one UTC execution record
  workflows/create-timestamp.yml   # Daily schedule and manual workflow
logs/execution_log.json            # Recorded execution history
scripts/
  hello_world.cob                   # Prints a greeting
  prime_calculator.cob              # Checks whether an integer is prime
```

## Improvements to consider

- **Harden log updates:** validate the existing JSON before appending and write updates atomically to avoid leaving a corrupt or partially written history.
- **Avoid a growing commit log:** the workflow reads and rewrites the complete JSON file and creates a commit for every run. For a long-running history, consider a database, artifact storage, or periodic archival.
- **Add a readable dashboard:** the repository has no HTML/CSS/JavaScript dashboard source. A small GitHub Pages view could summarize run count, recent execution times, and delay trends, with clear UTC labels and a mobile-friendly chart/table.
- **Expand automated coverage:** tests cover cron delay and trigger handling; add workflow-level checks if the schedule or event wiring becomes more complex.

See [Code and UI improvement notes](docs/IMPROVEMENTS.md) for details and suggested priorities.

## License

This project is licensed under the [Apache License 2.0](LICENSE).
