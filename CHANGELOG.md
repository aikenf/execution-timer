# Changelog

Notable changes to this project are documented here.

## [Unreleased]

## [0.2.0] - 2027-01-01

### Added

- Calculate scheduled-run delay in seconds from the workflow's daily UTC cron expression.
- Record the trigger, scheduled timestamp, and measured delay for each new execution.
- Record `null` scheduled timestamps and delay for manual and local executions.
- Add unit tests for delay calculations, date boundaries, and unsupported schedules.

### Documentation

- Document the measurement scope, JSON fields, and the limitation that delays beyond 24 hours can be ambiguous.

### Compatibility

- Existing execution records are preserved unchanged; the new fields are present on records appended by the updated logger.
