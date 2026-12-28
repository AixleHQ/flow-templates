# Agentic Data Migration

A board that migrates a legacy database into a new application continuously. Each entity (people, classes, payments…) moves on its own: an agent proposes the mapping from evidence, another writes and tests the loader, CI and an adversarial review gate the merge, a nightly rehearsal loads it on a masked copy of the real data, and an auditor judges every run by eleven reconciliation rules. People decide questions, UAT and cutover.

You get the method, 12 workflows and a contract for your engine. **You bring the engine**: the code that reads the legacy data and writes the new system. Repo Bootstrap reads your repository and tells you what is missing.

## The flow

`Backlog → Analysis → (Mapping Review) → Build → CI check → Code Review → Landing → Rehearsal → Rehearsal Result → Verified`, then Snapshot and a two-step UAT (dry-run, a person approves, apply). On Hold, Blocked and Human-gated sit beside it.

| Workflow | What happens |
|---|---|
| **Planner** | Releases entities in dependency order under work-in-flight and open-PR caps, critical path first; triages Blocked and On Hold |
| **Analyze Entity** | Target model, where legacy writes and reads each value, what the masked data holds; the mapping PR; a question to the client only as the last resort |
| **Build Binding / CI Check / Review / Land** | An idempotent loader with tests on synthetic rows; CI routed by cause; review against the mapping line by line; nine checks before a merge commit |
| **Run Dispatch / Run Report** | Starts your migrate and snapshot workflows, gates the card on the run, judges the report by rules R1–R11, files a card per new quarantine group |
| **Drift Intake** | Watches the new application's models; a changed model sends a Verified entity back to re-verification |
| **Nightly Rehearsal, Migration Report** | A from-scratch rehearsal every night; a weekly readiness comment |
| **Repo Bootstrap** | One PR: `MIGRATION.md` filled in from your engine, `migrate` and `snapshot` workflow skeletons, a reference mapping, budgets |

## Ideas worth knowing

- **The second run writes nothing.** Each rehearsal runs twice; the second proves idempotency.
- **Quarantine, not failure.** A row that cannot be written is set aside with a reason naming the column and rule, never the value.
- **App ask.** The migrator never writes a missing target model: it asks the application team and parks the card.
- **No real data in agent hands:** a masked copy, synthetic fixtures, and a review that blocks any real value.

## What you need

A target repository with CI and write access, a masked copy of the legacy data (or the plan to build it), a snapshot procedure, a rehearsal environment, and agent seats. [Preparing](https://github.com/sergei-vasilev-dev/agentic-data-migration/blob/main/docs/preparing.md) has the checklist and the first week; [Concepts](https://github.com/sergei-vasilev-dev/agentic-data-migration/blob/main/docs/concepts.md) takes five minutes.

## Assumptions

GitHub and GitHub Actions; the engine's runs are `workflow_dispatch` workflows that upload a JSON report; tuned on Claude Code; chat optional; no skills bundled beyond the method, and BMAD stays off.

Next: [SETUP.md](SETUP.md). Source and docs: [github.com/sergei-vasilev-dev/agentic-data-migration](https://github.com/sergei-vasilev-dev/agentic-data-migration).
