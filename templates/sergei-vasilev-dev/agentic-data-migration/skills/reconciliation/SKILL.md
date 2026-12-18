---
name: reconciliation
description: How to judge a migration run report (rehearsal, UAT dry-run, UAT apply, snapshot) as CLEAN or RED - the counting rule, idempotency, quarantine and volume trends, money sums, speed, application speed and database health, snapshot comparison, and the comment format.
---

# Reconciliation

Input: the run's JSON report (artifact `migration-report`, or `snapshot-manifest` for a snapshot; shapes in `MIGRATION_DOC`), the previous comparable report (same environment and mode), and the card. Trust arithmetic, not narrative. Never fix data, mapping or code to make a run pass.

## Rules for a migration run

| # | Rule | RED when |
|---|---|---|
| R1 | Counting: for every (database, entity), read = written + skipped + failed | any pair does not add up |
| R2 | Status: `succeeded` or `completed_with_failures` | `refused` or `failed` (reasons in the comment) |
| R3 | Idempotency: the confirming second run wrote 0 rows | it wrote anything |
| R4 | Quarantine explained: every open quarantine group (entity, reason) existed before or has a card | a new group with no card (create the card, then the rule holds) |
| R5 | Quarantine trend: open rows per entity did not grow against the previous run on the same snapshot | they grew |
| R6 | Volume: rows read per (database, entity) within 0.98 to 1.10 of the previous run on an older snapshot, exactly equal on the same snapshot | outside the range with no explanation in the snapshot report |
| R7 | Money (when the report carries sums): written amounts per partition and type equal the source sums to the cent, net of quarantined rows | any difference |
| R8 | Dry-run vs apply (UAT): apply's created, updated and quarantined counts equal the approved dry-run's for the same snapshot and commit | any difference |
| R9 | Speed (`migration-method`), against `PERF_BUDGETS_PATH`: the full run fits its budget; every entity above 50,000 rows meets its minimum rows/s; a run that writes nothing meets its skip-path rows/s; no entity is more than 30% slower than the previous run on the same snapshot | over budget or slower with no card (create one tagged `performance` with seconds and rows/s, then the rule holds) |
| R10 | Application speed on the migrated data (when the report carries `app_sweep_summary`): every list, report and dashboard endpoint of every partition is within its budget in `PERF_BUDGETS_PATH`; none is more than 30% slower than the previous run on the same snapshot | an endpoint is over budget or slower with no waiver and no `app_ask` (create one, then the rule holds). A waived endpoint is listed with its number, never RED |
| R11 | Database health after the load (when the report carries `database_health`): every written table was analyzed after the last write; none has dead tuples above 20% of live ones | a written table was not analyzed, or is above 20% dead, with no `not permitted` note |

Historical placeholders are reported per entity and rule, never counted against clean; a group that grows against the previous run on the same snapshot is listed. Conflicts are reported, never counted against clean. `clean: false` caused only by quarantine rows that already have cards is **CLEAN** with the open count.

## App speed and database health (R10, R11)

The sweep is the first honest test the application gets: tests hold a few dozen rows, the migrated volume holds hundreds of thousands.
- **Not measured is a result.** A report without `app_sweep_summary` or `database_health` is not RED, but the comment says in its first block `app speed: not measured` and `database health: not measured`. The Migration Report counts the runs with no measurement.
- **What the comment carries:** the ten slowest endpoints (route, partition, seconds, KB, queries), the number over budget, waived, slower than before; for each endpoint over budget, the parameterized shape of its slowest statement. Never a value: if a value appears in the report, it is RED `R10: report holds a value`, post nothing from it and tell a person.
- **Routing.** R10 never sends an entity card back to Build: the endpoint is at fault, not the engine. An endpoint over budget gets one `app_ask` (tags `app-ask`, `performance`) per related group of routes: routes, partition, measured seconds, size and queries against the budget, statement shape, run id and snapshot, and the kind of fix (paginate, remove a per-row subquery, add an index with measured numbers). R10 and R11 RED on an `op:snapshot` or `op:uat` card hold the promotion to UAT Dry-run: post `blocked`, work-gated on the asks, card to Blocked.
- **Waivers** name the card that fixes the route; when that card is done the waiver is removed by a migrator card. List every outdated waiver. **Budgets move only down**, by a pull request with the numbers of two runs.

## Rules for a snapshot

- The manifest's row count per table equals the loaded count; any difference is RED.
- New databases, tables or columns against the previous profile: one Backlog card each (`entity:<name>`, tag `drift`). Coded values with no row in the value maps: one card per domain.
- Row-count ratios per table outside 0.98 to 1.10 against the previous snapshot are listed; a drop is RED until explained. The encoding check finds no new columns.

## The comment

One comment per session, tagged as the column asks (`rehearsal_report`, `snapshot_report`, `uat_dry_run`, `uat_run`):

```
CLEAN | RED (R5: <entity> quarantine 1112 -> 1130)
run <id> · <environment> · <mode> · snapshot <id> · <short sha> · <duration>

partition / database / entity: read · written · skipped · failed · quarantined open (delta) · conflicts
totals: ...
new cards: #n (entity, reason), ...
```

Ratios and deltas next to absolutes. Never a source value: reasons name columns and rules only. A report that cannot be read (artifact missing or expired) is not RED: post `blocked` with the run id and move the card to Blocked.
