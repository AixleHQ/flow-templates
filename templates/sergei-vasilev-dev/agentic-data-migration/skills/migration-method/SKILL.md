---
name: migration-method
description: The migration method of this board - where the engine, the mapping and the masked data copy live, which paths a migrator may change, the snapshot-load-run-report pipeline and its environments, what a rerun does to existing data, historical rows, speed at scale, app asks, and what a step must never do.
---

# Migration method

## Where things are

| What | Where | Mode |
|---|---|---|
| Engine, bindings, tests | target repository, inside `MIGRATOR_PATHS` | write: branch `migrator/<card>`, pull request |
| Mapping | `MAPPING_DIR` in the target repository | write: same |
| The engine's contract | `MIGRATION_DOC` (commands, formats, workflow inputs) | update in the same PR as any behaviour it describes |
| Masked copy of the legacy data | `MASKED_COPY`, mounted under `/workspace/assets/` when attached | read only |
| Legacy application | the legacy repository | read only |
| Anything else in the target | other models and migrations, the frontend, CI workflows, infrastructure | never: an `app_ask` |

`MIGRATOR_PATHS` is the authoritative list. Code Review blocks a pull request that touches any other path. Legacy code says **why** a value is what it is; the masked copy says **what** the data holds; the target's models say **where** it goes. Readiness of an entity lives on the board (its column), not in a file.

## Pipeline

1. **Snapshot** (`SNAPSHOT_WORKFLOW`): a consistent copy of the legacy data, with a manifest (snapshot id, host, data-as-of time, checksum, row count per table). The dump options never change between snapshots: another charset or format rewrites the hash of every text row and floods UAT with false conflicts.
2. **Load**: the snapshot is restored into the environment's legacy database (the migrate workflow does it when that database holds another snapshot).
3. **Run** (`MIGRATE_WORKFLOW`): the engine reads every entity of every in-scope database in binding order. The row hash makes reruns incremental.
4. **Health and sweep** (when the engine has them): after a run that wrote rows, statistics are refreshed on written tables, and the application's list, report and dashboard endpoints are called on the migrated data and timed against `PERF_BUDGETS_PATH`.
5. **Report**: the run's JSON report, judged with the reconciliation skill.

## Environments

| Environment | Holds | Who looks at it |
|---|---|---|
| rehearsal | legacy copy and a disposable target, apart from everything else | nobody browses it; reports only |
| uat | legacy copy and the UAT application database | the client and the team; never an agent's browser |
| production | at cutover | manual trigger only; no step starts it |
| qa / dev | never legacy data | agents walk them, so real rows must not be there |

## What a rerun does

| Source row | Result |
|---|---|
| unchanged since the last write | skipped, nothing written |
| changed | each bound field follows legacy unless the application edited it since the last write; then the application's value stays and a conflict is recorded when legacy changed that field too |
| new | created, with a link row to its source |
| deleted in legacy | not detected; nothing is deleted in the target |
| breaks a target constraint | recent row: quarantined with a reason naming the column and the rule, retried on every run; historical row: see below |
| binding `version` bumped | every row of that entity is written once |

## Historical rows

Applies only when `HISTORICAL_YEARS` is a number; `unset` means no historical rule. A row is **historical** when its history date (the column the mapping names for the entity; else `modified`, then `created`) is more than `HISTORICAL_YEARS` before the snapshot date. Analysis splits every count by this cutoff.

- A historical row keeps its structure and meaning. It is never reclassified, merged, excluded or quarantined because a value is missing or invalid, and a value is never guessed.
- A missing or invalid value the target requires gets an explicit placeholder that cannot pass for real data: text `Historical record: <field> not in legacy`; a link or an email on a reserved never-resolving domain such as `historical-record.invalid`. A nullable field stays empty.
- The original value's absence and the rule go to a marker on the link row (`payload.historical`), never a real value. The report counts placeholders per entity and rule.
- A placeholder never notifies, charges or signs in anyone; placeholder users are inactive with unusable credentials.
- Recent rows are migrated too, with the same placeholder plus an open review (`<field>: needs <what>`) so an admin fixes it before cutover. A recent row is quarantined only when no placeholder can satisfy the target, and then an `app_ask` follows.
- If the target cannot hold the placeholder or the marker, that is an `app_ask`, not an exclusion.

## Speed at scale

- **Two budgets.** The first load of an environment runs days before cutover and may take hours. The cutover delta runs while legacy is frozen, so it must be short, and a delta is almost all skips: a run that writes nothing must still read thousands of rows a second. Set both budgets on day one (`PERF_BUDGETS_PATH`, reconciliation R9).
- **Round trips set the speed in the cloud.** One database statement costs about half a millisecond, so a statement per row caps any loop near 1,000 rows/s whatever the code does. Count statements per row on the skip path and the write path with query-count tests. Keep the unchanged-row path page-level: compare hashes after the page's link query, open a savepoint only for a row that writes.
- **Measure before picking a lever.** Compare seconds and rows/s per entity on a write run and on a no-op run. A uniform rate across simple and complex entities points to fixed per-row overhead, not to a binding. Hashing in SQL and parallel runs are not first steps.
- **Know the write path before the binding.** List everything a save runs in the target (signals, `save()` overrides, validators, triggers) and check that every per-row query has an index behind its filter. One missing index halved a student load.
- **Levers, in order:** bulk writes for new rows (then do set-based what the skipped receivers would have done); mute a per-row receiver whose result can be recomputed and run its set-based equivalent once per entity (never mute one that validates or protects: enforce it in the binding); cache lookups per run and fetch a page's foreign keys in one query; an index on the migrator's own tables ships in its own migration, an index on a target table is an `app_ask` with measured rows/s before and after.
- **The application is part of the speed.** A list that returns the whole tenant, a report with a subquery per row, statistics that predate the load: none fails a test with fifty rows, all fail on the first migrated tenant. Every rehearsal ends with the sweep and the health step when the engine has them. What the migrator can fix it fixes; what lives in the application is an `app_ask` with the measured numbers. A slow endpoint is never hidden by a smaller sample.
- **Measure locally first.** A change on an entity above 50,000 rows, the image or the write path is rehearsed on a laptop with the runtime image before the cloud: a deploy cycle costs an hour, the local run shows the same failure in minutes. A person runs it (agents have no Docker); Build asks for it in its comment.

## App asks

When the target needs a model, field or choice it does not have, the migrator does not write it. Post one `app_ask` comment: title, where in the target, why (legacy evidence as aggregates and `file:function`), done-when. When `APP_ASK_WEBHOOK_URL` is not `none`, POST the same text there; otherwise tag the card `app-ask` so a person relays it. Move the card to On Hold. Drift Intake brings it back when the model lands on `INTEGRATION_BRANCH`.

## Never

- Never copy a real row (name, email, phone, address, date of birth, licence, payment, message text, note) into a repository, comment, log line, fixture, report or quarantine reason. Aggregates, shapes and synthetic rows only; rows of the masked copy do not go into fixtures either.
- Never change the target outside `MIGRATOR_PATHS`, never change the legacy repository, never quote a secret from its configuration.
- Never connect to a legacy server or to any database. The masked copy is a local file; runs happen only through the GitHub workflows.
- Never open UAT or production in a browser.
- Never guess a coded value: an unknown code gets its domain's placeholder choice (an `unknown` or `other` value where the target has one) and an open review naming the column; with none, it is a quarantine reason naming the column.
- Never wait for a run or for CI inside a session: create the gate, move the card, finish.
