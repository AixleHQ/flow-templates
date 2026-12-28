# Agentic SDLC: Trunk-Based Delivery

Put a card in Backlog. Agents design it, build it, review it, merge it on green, deploy it, and walk it in a real browser on staging. People step in for four things only: a legal or security call, a credential, an irreversible action, a stuck pipeline.

It grew out of a production project of 700+ cards with up to eight agent sessions on one repository; each rule exists because skipping it once cost real runs, conflicts or a red main ([field notes](https://github.com/sergei-vasilev-dev/agentic-sdlc/blob/main/docs/field-notes.md)).

## The flow

`Backlog → Tech Design → (Design) → Implementation → CI check → Code Review → Landing → Verify → Accepted`

| Stage | What happens |
|---|---|
| **Planner** (schedule) | Releases cards that share no file, under a work-in-flight cap and an open-PR cap; unsticks and triages Blocked. Exits in one line when nothing can change. |
| **Scope Change** | The only stage that changes what the product is: slices big asks into stories, or closes them as covered. |
| **Tech Design / Design** | Implementation-ready spec with the files to touch; draws only missing screens, a person approves them. |
| **Implementation** | Branch, code, tests, the repo's fast checks, one PR, a CI gate. Never waits on CI. |
| **CI check / Code Review** | Routes conflict, red, never-started CI and flaky tests differently; review is adversarial: does each criterion have a test that would fail if it broke? |
| **Land / Verify** | Merge on green, sync to staging; then a browser walk of every criterion with screenshots, isolation between accounts, and a UI comparison. |
| **Main Red Intake** | Webhook turns a red main or nightly run into one work order; other cards wait behind it. |
| **Release Check** | Your release checklist, run against staging in parallel lanes; one card per failing case and a diff against the previous run. |
| **Repo Bootstrap** | One PR that installs the repository contract (below). |

Also: Chat Intake, Unblock Digest, Progress Report, Plan Bootstrap.

## Why trunk-based

Each story merges once, into the integration branch, after review and green CI; it is accepted on staging afterwards. No second merge, no drifting staging branch, rejections fixed forward. The trade-off: main can hold a story not yet accepted, so production stays a person's call and risky work goes behind flags.

## Autonomy

| `AUTONOMY` | Product questions | Merges |
|---|---|---|
| `autonomous` | agents decide on the most likely reading and record it | on green |
| `balanced` | agents decide inside a story; ask on scope, cost, spec changes | on green |
| `conservative` | agents ask | after a person approves |

The four human gates apply in every mode.

## What your repository needs

Stack-agnostic: agents learn your stack from `AGENTS.md`. Repo Bootstrap opens the PR that adds it, plus `.github/workflows/` for the red-main webhook, conflict marker and staging sync. A product spec, plan, design rules and release checklist are optional; every path is a config item. Details: [repository contract](https://github.com/sergei-vasilev-dev/agentic-sdlc/blob/main/docs/repository-contract.md).

## Assumptions

GitHub + Actions; a shared staging deployed by a workflow with `workflow_dispatch`; tuned on Claude Code; chat optional (the board carries everything without it); no skills bundled, and BMAD stays off.

Next: [SETUP.md](SETUP.md). Source and docs: [github.com/sergei-vasilev-dev/agentic-sdlc](https://github.com/sergei-vasilev-dev/agentic-sdlc).
