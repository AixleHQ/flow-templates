---
name: replatform-playbook
description: What to set up on day one of a legacy replatforming - board, CI/CD, rehearsal infrastructure, snapshots, analysis order, engine speed. Read it when starting a migration project, adding a column or workflow to a migration board, or changing the CI that migrator pull requests pass through.
---

# Replatform playbook

Each rule has an incident behind it that shows what goes wrong without it. Set these up before the first entity card is released.

## Board

- **Every automated column has its trigger, tested.** A column whose purpose says "entry fires X" gets its trigger when it is created, and a throwaway card proves it before real cards arrive.
- **Prompts quote the real workflow contract.** A step that dispatches a workflow lists that workflow's actual inputs and run name; when the workflow file changes, the prompt changes in the same pull request.
- **Waits are not failures.** A card waiting for a machine says `wait: <what> <id>` and returns without a retry cap. Retry caps are only for hiccups.
- **Review reports every blocking finding at once.** A later review blocks only on lines changed since the previous one, or a card reaches the loop cap with one new finding per round.
- **A size limit with a sha-bound exception.** Set a limit (`MAX_PR_LINES`) plus a human `size approved at <sha>` decision. Generated files count toward the size: keep them small or out of the diff.
- **Decision policy on day one.** Agents decide team (MT) questions themselves and record the decision. A person decides only legal, privacy, money and client facts.
- **Critical path first.** Tag the chain that decides the finish date and release it before anything else, under a work-in-flight cap and an open-PR cap.

## CI/CD

- **Push runs on the integration branch never cancel each other:** `cancel-in-progress: ${{ github.event_name == 'pull_request' }}`. Frequent merges otherwise cancel every long run, so main has no verdict for hours and landing stops.
- **"Main is green"** means the newest completed run that was not cancelled is a success.
- **Reduced, path-scoped checks for migrator-only pull requests.** Flaky suites unrelated to the migration must not block it; a flaky test gets its own card the day it is seen.
- **Lost push events.** When a pull request head has no checks 10 minutes after its push, push one empty commit.
- **Pull requests that pass alone can break main together** (a query-count test plus a new validation sample). A red main caused by the migrator is fixed forward within the hour.
- **Secret scanning reads the whole history.** Fixtures use synthetic values that look like no key or token from the first commit, or branches must be squashed.
- **The runtime image carries every runtime input** (mapping, profile SQL, value maps), and CI fails when one is missing. Otherwise rehearsals refuse because a file was not in the image.

## Rehearsal infrastructure before the first binding

Build the whole chain before entity work starts: rehearsal database, snapshot storage, runtime parameters, task definitions, cloud roles, dispatch workflows and report artifacts. Every merged binding then rehearses on real data the same day. Building it after 17 bindings leaves a backlog of unverified cards and late surprises such as a missing index.
- **Infrastructure as code:** a person applies saved plans and deletes the plan files afterwards, because they hold secrets.
- **A local rehearsal of the runtime image:** a cloud deploy cycle costs an hour; the local run shows the same failure in minutes.

## Snapshots

- **Prove where a dump comes from before trusting its date.** A host labelled "staging" was a copy of live made days before the dump, so the data was older than the snapshot id said. The manifest records the host, the data-as-of time and the server time zone.
- **MyISAM needs a global read lock for a consistent dump:** take it from a fresh copy of live, or from live in a quiet window.
- **Fixed dump options** (binary charset, hex blobs): any change rewrites every text row's hash.
- **Uploaded files** that rows point to travel with the snapshot as a checksummed archive.

## Analysis order

- **Target-model gaps first, money first.** Before upstream entities are built, run one pass over every entity listing values the target has no home for, and file every app ask in week one. A target that computes prices live and stores no charges only comes out when the money card starts.
- **Week-one decisions:** the historical cutoff, the placeholder policy, and "migrate everything" versus exclusions.
- **Confirm the scope against the live product.** Which sites or tenants are live comes from the client's public face, not from database names.
- **Reference data the new application replaces** (a ZIP-code table) is dropped early, with a card for the modern replacement.

## Engine speed from day one

- **Two budgets:** the first load (hours are fine) and the cutover delta (frozen legacy, minutes). Set both and judge every rehearsal against both.
- **Count statements per row.** A savepoint per unchanged row capped every no-op run near 600 rows/s. Keep the skip path page-level.
- **Bulk for new rows from the first binding**, with an index behind every per-row lookup on the write path.
- **Report seconds and rows/s per (database, entity)** from the first run.
