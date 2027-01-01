# Code and UI improvement notes

Execution Timer is currently a compact scheduled GitHub Actions workflow and JSON log. These suggestions focus on making the timing measurement more useful and the history easier to understand without adding unnecessary infrastructure.

## Code

### 1. Record the scheduled time and calculate lateness

The workflow runs on a cron schedule, but the Python script records only when it executes. As a result, the current log cannot tell how late a scheduled run was. Add a scheduled-time value to each record and calculate:

```text
delay_seconds = actual_start_timestamp - scheduled_timestamp
```

For scheduled runs, the workflow can pass the intended schedule time to the script; for a manual run, mark the trigger as manual and leave scheduled-time/delay fields absent or null. Keep all timestamps in UTC and document that GitHub Actions schedules are best-effort.

### 2. Make log writes resilient

The script assumes the existing file is valid JSON with an `executions` list, and it rewrites the whole history in place. Validate the loaded structure and write to a temporary file before replacing the original so a failed write does not destroy the previous log. Report malformed data as an error rather than silently replacing it.

### 3. Plan for history growth and concurrent runs

Every successful workflow run appends an entry and commits the complete JSON history. That is simple and appropriate for a small log, but both repository history and update cost grow over time. If run frequency or history grows, archive old records or move the data to storage designed for append-oriented events. Configure workflow concurrency if scheduled and manual runs must not race while updating `main`.

### 4. Add focused tests

Tests should cover creating a new log, appending to an existing log, UTC timestamp fields, malformed input, and the scheduled-versus-manual record shape. Keep the clock and output path injectable if needed to make those cases deterministic.

## UI

There is no dashboard implementation in the repository today; the project currently consists of the workflow, logger, and JSON history. The repository metadata points to a GitHub Pages homepage, but the checked-in source does not include a dedicated page or visualization.

A useful first UI would be a lightweight GitHub Pages dashboard that reads the public JSON log and shows:

- Most recent run and its UTC time.
- Recent runs in a sortable, accessible table.
- A chart of actual execution time and, once available, cron delay.
- A clear empty/error state when the log cannot be loaded.

Use responsive layout, readable contrast, keyboard-accessible controls, and explicit UTC labels. Avoid presenting actual run times as schedule-delay measurements until the intended schedule time is recorded.

## Suggested order

1. Define a versioned log schema that distinguishes scheduled and manual runs.
2. Implement and test delay calculation and resilient log writing.
3. Add the dashboard against that documented schema.
4. Revisit storage and archival if the history becomes large.
