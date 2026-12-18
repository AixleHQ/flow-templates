# Setup

The install creates the board, agents, skills, workflows and config items, and leaves every trigger **inactive**. Work through these steps in order.

## 1. Connect GitHub and attach the repositories

Attach the **target** repository (the new application and engine) with write access. Attach the **legacy** repository read only; it is optional, and without it agents work from the data alone.

## 2. Check `MIGRATOR_PATHS`

It lists every path a migrator change may touch. Too narrow and Code Review blocks legitimate PRs; too wide and agents can change the application. Start with the engine, its tests, the mapping and `MIGRATION.md`.

## 3. Add agent members and a runner team

A card entering an automated column with no assignee never starts a run. Add the agent users as project members, ideally as a project team whose id goes in `RUNNER_TEAM_ID`: Flow then hands each run to the first member who has quota.

## 4. Run Repo Bootstrap

Create a Backlog card, move it nowhere, and run **Repo Bootstrap** on it. It reads your engine, CI and models and opens one PR with `MIGRATION.md`, skeletons of `migrate.yml` and `snapshot.yml`, a reference mapping and performance budgets. It also lists every capability the board expects and your repository lacks, each as a suggested `engine` card. Review the PR carefully, make `CI_CHECK_NAME` a required check, and merge.

## 5. Wire and prove the run workflows

Fill the placeholders in `migrate.yml` and `snapshot.yml` with your engine's commands. Run each once by hand: the migrate workflow in `rehearsal` / `dry-run`, the snapshot workflow end to end. Check that the run name contains `card-<n>` and that the artifacts upload as `migration-report` and `snapshot-manifest`.

## 6. Attach the masked copy

Upload the masked copy of the legacy data as a project asset, put its name in `MASKED_COPY`, and attach it to the **Analysis**, **Build** and **Review** steps. Never give a step a connection to the real data. No masked copy yet: leave it `unset`; agents work from the profile files and ask more questions.

## 7. Test one column at a time

Drop a hand-made `entity:<name>` card into Analysis. Read its comment. Move it to Build, then on. Fix the prompt or `MIGRATION.md`, not the card. A throwaway card proves each trigger before real cards arrive.

## 8. Turn the triggers on

In this order: the column triggers, the Planner, Drift Intake, Migration Report. **Nightly Rehearsal last**, only when the engine writes in bulk and the rehearsal environment exists. Schedules run unattended, so every step they start needs auto-run; the checklist names any that lack it. They install in UTC.

## 9. Fill the backlog

One `entity:<name>` card per entity group, tagged `critical-path` for the chain that decides the finish date. File every app ask in week one.

## Runtime notes

- Agent containers need outbound access to GitHub. A run is billed to the card's assignee, or to the team member Flow picks.
- On a self-hosted Flow that GitHub cannot reach, no webhooks arrive: gates resolve through Flow's reconciliation sweep 10–15 minutes after creation, and every stage waits that long.
- Agents never start production, never open UAT in a browser, and never connect to a database.
- BMAD is off on every step on purpose; keep it off.
