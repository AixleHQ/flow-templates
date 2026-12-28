# MIGRATION.md

The contract between this repository's migration engine and the agentic data-migration board. Agents read it before anything else and find sections by their headings: keep the headings, fill in the content. A section that does not apply says so in one line.

## Project

<!-- Two or three sentences: what is migrated from what to what, the stack of the engine, where it lives. -->

## Layout

| What | Path |
|---|---|
| Engine and bindings | <!-- backend/apps/legacy_migration/ --> |
| Tests and synthetic fixtures | <!-- backend/apps/legacy_migration/tests/ --> |
| Mapping | <!-- docs/migration/ (`MAPPING_DIR`) --> |
| Performance budgets | <!-- docs/migration/perf-budgets.yaml (`PERF_BUDGETS_PATH`) --> |

`MIGRATOR_PATHS` (config item) lists every path a migrator change may touch; Code Review blocks anything else.

## Commands

Agents run in a container with no Docker and about 4 GiB of memory. One out-of-memory kill ends the session: keep every command within that.

### Setup
<!-- Install dependencies, one command per line. -->

### Fast checks
Run before every push, on what the branch changed.

| Area | Commands |
|---|---|
| <!-- engine --> | <!-- lint · types · the migrator's tests with the CI settings --> |
| <!-- mapping --> | <!-- the mapping check (coverage, targets exist, value-map domains, no dependency cycle) --> |

### Local rehearsal
<!-- Optional. How a person rehearses the runtime image on a laptop, or `none`. -->

## Mapping

<!-- Format of the mapping files (see mapping.example.yaml): where entities, columns, statuses, value maps and questions live, and the command that regenerates the coverage report. Rules in the `mapping-format` skill. -->

## Bindings

<!-- How an entity loader is written: base class or function, hooks (resolve, match, exclude, after_write), registration and run order, the link table (source database, table, key, hash, binding version), the quarantine table, how a conflict is recorded, how a binding version is bumped. -->

## Data access

<!-- The masked copy of the legacy data: format (DuckDB, SQLite, Parquet), how personal columns are masked (equal values stay equal, shapes kept), what is not copied, how to open it. `none` when there is none. -->

## Environments

| Environment | Legacy copy | Target | Who looks at it |
|---|---|---|---|
| rehearsal | <!-- --> | <!-- disposable --> | reports only |
| uat | <!-- --> | <!-- UAT application database --> | client and team |
| production | at cutover | manual trigger only | |

## Workflows

### Migrate (`MIGRATE_WORKFLOW`)
Triggered by `workflow_dispatch`. Inputs: `environment` (`rehearsal` | `uat`), `mode` (`dry-run` | `apply` | `apply-confirm` | `from-scratch`), `snapshot` (an id or `current`), `card` (the board card number). Run name contains `card-<n>`. It loads the snapshot into the environment's legacy copy when that copy holds another one. Uploads artifact **`migration-report`**.

### Snapshot (`SNAPSHOT_WORKFLOW`)
Triggered by `workflow_dispatch`. Input: `card`. Takes a consistent copy of the legacy data with fixed dump options, stores it, uploads artifact **`snapshot-manifest`**: `snapshot_id`, `taken_at`, `source_host`, `server_time_zone`, `sha256`, `row_count` per table.

## Report format

The `migration-report` artifact is JSON. The board reads these fields (reconciliation rules R1–R11):

```json
{
  "run_id": "...", "environment": "rehearsal", "mode": "apply-confirm",
  "snapshot_id": "...", "code_sha": "<commit the image was built from>",
  "status": "succeeded | completed_with_failures | refused | failed",
  "duration_seconds": 0,
  "entities": [
    {"database": "...", "partition": "...", "entity": "...",
     "rows_read": 0, "rows_written": 0, "rows_skipped": 0, "rows_failed": 0,
     "rows_conflicted": 0, "quarantine_open": 0, "seconds": 0.0,
     "placeholders": {"<rule>": 0}, "sums": {"<type>": "0.00"}}
  ],
  "quarantine": [{"entity": "...", "reason": "<column and rule, never a value>", "count": 0}],
  "app_sweep_summary": {"endpoints": [{"route": "...", "partition": "...", "seconds": 0.0, "kb": 0, "queries": 0}]},
  "database_health": {"tables": [{"name": "...", "last_analyze_after_write": true, "dead_tuple_share": 0.0}]}
}
```

`app_sweep_summary` and `database_health` are optional (a report without them is "not measured"). A value from the legacy data never appears anywhere in the report.

## Target model files

<!-- Globs Drift Intake reads for changes to the target's models, schema migrations and roles, e.g. backend/apps/*/models.py, backend/apps/*/migrations/*.py. Exclude the migrator's own paths. -->

## Never

<!-- Project rules a migrator change must never break, beyond the board's own (no real data, only MIGRATOR_PATHS). -->
