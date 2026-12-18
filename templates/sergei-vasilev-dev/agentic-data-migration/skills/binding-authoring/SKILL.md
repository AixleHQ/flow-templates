---
name: binding-authoring
description: How to add or change an entity binding (the loader of one entity) in the migration engine - the rules every binding follows, the tests and synthetic fixtures it needs, idempotency, quarantine and conflicts, and what the pull request says.
---

# Binding authoring

A **binding** is the loader of one entity: it reads that entity's legacy rows page by page and writes the target. The engine's concrete shape (class, hooks, registration, run order) is in `MIGRATION_DOC`; follow it and the existing bindings. The rules below hold for any engine.

## Rules

- **Implement exactly the merged mapping** for this entity: field, transform, filter, value map, exclusion. Nothing more.
- **Scope.** Every lookup and write is scoped to the database's `ISOLATION_UNIT`. Never read or write another partition.
- **Every written row has a link row** to its legacy source (database, table, key), carrying the source hash and the binding `version`. Never reuse a legacy id as a target key: ids collide across databases.
- **Idempotent.** A rerun with an unchanged source writes nothing. Nothing reads the current time inside a transform. A change to written values bumps the binding `version`, which rewrites every row of the entity once.
- **Quarantine.** A recent row that cannot be written is quarantined with a reason that names the column and the rule, **never the value**, and the run goes on. A historical row is handled by the historical rule of `migration-method`, never quarantined for a missing or invalid value.
- **Conflicts.** A target field the application edited since the last write keeps its value; a conflict is recorded when legacy changed it too. Conflicts are reported, never counted against clean.
- **Coded values** go through the value maps keyed by (domain, database, value). Never hard-code a per-database id.
- **Dropped columns** (secrets, merchant credentials, passwords) are never listed in a binding, so they are never selected.
- **Dependencies.** A new binding is registered in dependency order, after the entities it reads.
- **Speed** (`migration-method`): for an entity above 50,000 rows the binding writes in bulk or the PR says why not. The PR lists the target's per-row receivers and queries with the index behind each and gives the rows/s measured locally. No query per row inside a lookup or hook when a per-run cache or one query per page does the job.

## Tests

- A binding test checks the binding against the real mapping: bound columns are non-dropped columns of the entity, nothing mapped is lost, every target field exists, run order is valid.
- Behaviour tests use fixture schemas with **synthetic rows** covering every branch: created, unchanged (second run writes 0), changed, application-edited field (conflict), excluded, and every quarantine reason. Names and emails are obviously fake (`student-1@example.test`). Never a row of the masked copy.
- A cross-partition case: a row of database A never touches partition B.
- Both sides of the historical cutoff with synthetic rows (one day before, on the date), when the rule applies.
- Nothing that looks like a secret is ever committed, not even once: secret scanning reads every commit of the branch, and a later commit cannot remove a value from an earlier one. Fixture passwords and keys are low-entropy and obviously fake, and constants holding them are not named `SECRET`, `PASSWORD`, `TOKEN` or `KEY`. If a pushed commit trips the scan, post `blocked` naming it and wait: only a person rewrites a pushed branch.

## Pull request

Title `loader(<entity>): <summary>` (an engine card: `engine: <summary>`). The body lists the mapping lines implemented, the fixture counts (read, written, skipped, failed per case) and anything the mapping left ambiguous. Only `MIGRATOR_PATHS` change.
