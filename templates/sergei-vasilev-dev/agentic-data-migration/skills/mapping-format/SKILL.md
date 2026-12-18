---
name: mapping-format
description: The rules every migration mapping follows whatever its file format - what it must cover, statuses, value maps, question ids for the client and the team, how a coverage check judges it, and how a mapping change travels as a pull request.
---

# Mapping format

The mapping is the contract between the legacy data and the target. **The file format belongs to the project's engine** and is described in `MIGRATION_DOC` (a reference YAML is in the repository kit as `mapping.example.yaml`). Keep the existing format when there is one. Whatever the format, these rules hold, and the project's coverage check should enforce them.

## What the mapping states

1. **Scope.** Every legacy database (or schema, or site) has a disposition: `migrate` with the target partition it lands in (the `ISOLATION_UNIT`: tenant, organisation, site), or `excluded` with a reason. Nothing is silently out of scope.
2. **Coverage.** Every legacy table of a migrated database is covered exactly once: as the source of an entity, as dropped with a reason (`dead`, `derivable`, `cms`), or as replaced by a value map.
3. **Columns.** Every column of a covered table has one entry: a target (`Entity.attribute`) with its transform, or `drop` with a reason. A missing entry, an empty target, a drop without a reason and a wildcard are errors. A column present in only some databases lists exactly those databases.
4. **Targets are real.** A target is a model and field that exists in the target repository, named as the target names it. A destination with no legacy column is listed as derived, with what it depends on. Missing target models are never invented: they become an `app_ask`.
5. **Filters and quarantine.** The conditions that exclude a row, and the conditions that quarantine one, name columns and rules, never values.
6. **Dependencies.** An entity lists the entities it depends on (parents, lookups). The graph has no cycle. The Planner releases by it.
7. **Value maps.** Every coded value maps by `(domain, source database, legacy value)`: lookup ids differ per database, so a bare id is never a key. A domain has a placeholder choice for unknown codes where the target has one.
8. **Status.** Each entity carries one: `proposed` (written by Analysis, in a PR), `approved` (merged, no open question), `blocked_on_target` (waiting for the target), `excluded`.

## Questions and decisions

- **MQ-n** — a question for the client; **MT-n** — a question for the team. Ids are scoped to the card that raises them: `MQ-<card>.<n>`; existing ids keep their numbers.
- A question is the last resort. Answer from the data and the code first; only what neither can decide (a price that changed after the snapshot, a business intent, a legal rule) becomes a question, and it states what the data shows, the recommended answer, and what changes if the answer differs.
- A person records the answer as a `decision` comment; the mapping is edited on the same branch and the question closes.

## Coverage check

`MIGRATION_DOC` names the command that runs the mapping check (and regenerates the coverage report). It runs in CI on every pull request. Run it before pushing when the toolchain is in the container; if it is not, say so in your comment, CI will run it.

## A mapping change is a pull request

Branch `migrator/<card number>`, title `mapping(<entity>): <summary>`, a draft, with the column table in the description. The mapping is edited by pull request only: nothing else changes it.
