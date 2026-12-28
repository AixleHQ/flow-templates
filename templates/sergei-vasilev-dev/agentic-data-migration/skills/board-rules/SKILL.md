---
name: board-rules
description: How every step of the migration board works the board and GitHub - one card and one comment per session, one branch and one pull request per card, creating and assigning cards, archived cards, gates instead of waiting, Blocked and Human-gated, the loop cap, and how a session ends.
---

# Board rules

Config items named in capitals (`INTEGRATION_BRANCH`, `MIGRATOR_PATHS`, …) are attached to your step: read them with `get_config_item`. `unset` or `none` means "not configured": follow the rule written for that case, never guess.

## Repositories

Clones are under `/workspace/repo/`. The **target** repository is the one that holds `MIGRATION_DOC` at its root: the new application and the migration engine. The **legacy** repository, when attached, is the old application: read only, never changed, never pushed. Read `MIGRATION_DOC` before anything else: it is the contract of this project's engine (commands, formats, workflow inputs).

```bash
TARGET=$(dirname "$(ls /workspace/repo/*/"$MIGRATION_DOC" | head -n 1)")
export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=safe.directory GIT_CONFIG_VALUE_0="$TARGET"
cd "$TARGET" && REPO=$(gh repo view --json nameWithOwner -q .nameWithOwner)
```

If `gh` has no credential, call `refresh_github_token` once and run the block again. Run every `gh` command with `-R "$REPO"`. Push only `migrator/<card number>`, never `INTEGRATION_BRANCH`. Only Land merges, with a merge commit.

## Language

English in every comment, pull request, commit, mapping entry and document, whatever language the card or a person used.

## The card

- A column-triggered session works only on the card that started it. Read its description, tags and newest comments before acting.
- **One comment per session**, tagged as your step says. If `board_add_comment` errors or returns no id, read the newest comments first and post only if yours is missing.
- Move the card only to the columns your step names. Agents never move a card out of a human column (Mapping Review, UAT Review, UAT Migrated, Human-gated). Only the Planner moves cards out of Blocked and On Hold.
- **One card, one branch, one pull request**: branch `migrator/<card number>` cut from `INTEGRATION_BRANCH`. A card whose work is already on `INTEGRATION_BRANCH` has no branch and no PR and goes straight on to Rehearsal.

## Creating cards

Create every card in **Backlog**, never in a column with a workflow: entering one fires it at once, against whatever the card holds at that instant. Fill it in completely (title, evidence, tags), assign it (`RUNNER_TEAM_ID` as `assignee_team_id` when set; otherwise round-robin over `board_list_members`), and move it only if your step says so. Look for an open card with the same entity and reason first, and comment there instead of creating a second. Titles: `<entity>: <what>`.

Tags: `entity:<name>`, `engine`, `quarantine`, `drift`, `re-verify`, `app-ask`, `op:snapshot`, `op:nightly`, `op:uat`, `report`, `needs-human-decision`, `critical-path` (the chain that decides the finish date: released first), `performance`.

## Archived cards

`board_list_tasks` returns archived and active rows together. Drop every archived row before counting, releasing or checking for duplicates.

## Never wait

Never poll CI or a workflow run and never sleep in a loop; one short wait of up to 20 seconds to find a run you just dispatched is allowed. Start the work, `board_create_gate` (`github_checks_completed` for a PR, `github_workflow_completed` for a run, repository `$REPO`), move the card to the next column, finish. The next column's workflow starts when the gate resolves. A waiting session holds one of the project's workers.

Waiting on a machine (an image, a deploy): one comment `wait: <what> <id>`, card to Blocked. The Planner returns it when the thing exists. A wait is not a retry and has no cap.

## Blocked and Human-gated

- **Blocked** — environment, a workflow or file that does not exist yet, a stale gate, a run that failed before migrating anything, a CI failure outside `MIGRATOR_PATHS` that a rerun did not clear. A `blocked` comment with the exact error (command, run id, first error line); card to Blocked.
- **Human-gated** — a legal, privacy or security ruling; an access grant or infrastructure change (including workflow files under `.github/workflows`); an irreversible action (production data, deleting data); a loop cap. A `blocked` comment naming the decision and who decides (`PRODUCT_OWNER` or `DELIVERY_LEAD`), tag `needs-human-decision`, card to Human-gated.
- A contradiction or a scope question is not a reason to stop: decide on the most likely reading, record it as an `assumption:` line in your comment, and go on.

## Loop cap

Count the returns to Build after the newest human `decision` comment: `ci` comments for red CI caused by the PR, `review_findings` that are BLOCKING, `rehearsal_report` RED blamed on code. Reruns, conflicts and failures outside `MIGRATOR_PATHS` are not returns. At `CI_LOOP_CAP`, do not send the card back: Human-gated.

## Ending

End with `finish_session` and one paragraph: what you did and where the card went. `fail_session` only when you could not even post the `blocked` comment. When `ESCALATION_CHANNEL` is `unset`, report on the board only and never mention chat.
