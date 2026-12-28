# Setup

The install creates the board, the agents, the workflows and the config items, and leaves every trigger **inactive**. Work through these steps in order. It takes about an hour, most of it reviewing one pull request.

## 1. Connect GitHub and attach the repository

Connect GitHub for the project and attach the application repository as `app` with **write** access. Implementation pushes branches and opens PRs, Land merges into the integration branch, and Verify writes `done` into the status file.

## 2. Add the agent members and, ideally, a runner team

A card that enters an automated column with no assignee never starts a run. Add the agent users (the people whose subscriptions pay for runs) as project members. Better still, create a project team with all of them and put its id into `RUNNER_TEAM_ID`: Flow then gives each run to the first member who still has quota, so a card keeps moving when one subscription runs out. Without a team, agents assign cards round-robin.

## 3. Run Repo Bootstrap

Create a card in **Backlog** titled "Install the repository contract" and run **Repo Bootstrap** on it from the workflow page. It reads your CI and manifests, fills in `AGENTS.md` (setup, fast checks, regenerate, testing strategy, merge rules), adds the workflow files, and opens one PR. Review it carefully. `AGENTS.md` is how every agent learns your stack, so the better it is, the fewer CI rounds every story takes. Then:
- **Webhook secrets.** Open the trigger "GitHub: main or nightly turned red" (Main Red Intake), copy its URL and token, and add them to the repository secrets `FLOW_WEBHOOK_URL` and `FLOW_WEBHOOK_TOKEN`.
- **Staging from its own branch** (the default): create `STAGING_BRANCH` from the integration branch if it does not exist, and add a `STAGING_PUSH_TOKEN` secret (fine-grained, contents and workflows write) so merges that change workflow files also reach staging. When staging deploys straight from the integration branch instead, set `STAGING_BRANCH` to that branch and `STAGING_SYNC_WORKFLOW` to `unset`.
- **Deploy dispatch.** Make sure the staging deploy workflow (`STAGING_DEPLOY_WORKFLOW`) has a `workflow_dispatch` trigger.
- **Required check.** Make `CI_CHECK_NAME` a required check on the integration branch.
- Merge the PR.

## 4. Add the test accounts

Verify and Release Check sign in to staging as real users. Put the passwords of `UAT_USER_LOGIN` and `UAT_ADMIN_LOGIN` into `UAT_USER_PASSWORD` and `UAT_ADMIN_PASSWORD`. For each further role, add `UAT_<ROLE>_LOGIN` and `UAT_<ROLE>_PASSWORD`, attach them to the Verify step and the Release Check steps, and name them in `docs/qa/release-checklist.yaml`. Agents never reset a password: a wrong one stops the card in Human-gated.

## 5. Plan (optional, recommended)

Commit your product spec at `SPEC_PATH` (`docs/product/PRD.md`), then run **Plan Bootstrap** once on a Backlog card. It writes `epics.md`, the dependency graph, `sprint-status.yaml` and `open-questions.md` into `PLANNING_DIR` through a PR. From then on, the Planner releases stories straight from the graph. Without a plan, set `PLANNING_DIR` to `unset` and the board is the plan: create cards in Backlog and the Planner releases them.

## 6. Check the config items

| Config item | Default | Change it when |
|---|---|---|
| `AUTONOMY` | from install | you want agents to ask more (`balanced`, `conservative`) or less |
| `PLANNER_WIP_CAP`, `PLANNER_OPEN_PR_CAP` | 6, 10 | you have more or fewer agent seats; past a dozen open PRs, conflicts start costing more than parallelism saves |
| `CI_LOOP_CAP` | 3 | returns from CI, review and Verify before a person must decide |
| `MERGE_METHOD` | `merge` | your repository squashes or rebases |
| `E2E_JOB_NAMES` | `e2e` | the CI jobs that run your browser suite, so a flaky one gets one rerun |
| `NIGHTLY_E2E_WORKFLOW` | `unset` | you run the full browser suite against staging every night |
| `DESIGN_DOC`, `REFERENCE_UI` | `docs/design/DESIGN.md`, from install | your UI rules live elsewhere, or a reference front or design file is the contract |
| `ESCALATION_CHANNEL`, `INTAKE_CHANNEL` | from install | you connect Slack or Teams |

## 7. Connect chat (optional)

Skip this to run on the board alone. Otherwise connect Slack or Teams, invite the bot to the intake channel, put the channel ids into `INTAKE_CHANNEL` and `ESCALATION_CHANNEL`, and add a **chat** trigger for **Chat Intake**: your provider, the intake channel, filter *text contains* `triage`, subject policy *none*. Tell the team that answers reach a card only through a message containing `triage`, or when a person moves the card.

## 8. Turn on the triggers

Activate the column triggers (Needs Planning, Tech Design, Design, Implementation, CI check, Code Review, Landing, Verify, Release Check), then the Main Red Intake webhook, then the Planner, Unblock Digest and Progress Report schedules. A schedule runs unattended, so every step it starts needs auto-run enabled; the checklist names the steps that are missing it. The schedules are in UTC: adjust them to your working hours. The Planner runs every two hours on weekdays and exits in one line when nothing can change.

## 9. First card

Create a card in **Backlog** with a title, a description of what is wanted, and how you would know it is done. Move it to **Tech Design**, or wait for the Planner. Watch the comments: every stage leaves exactly one, and the tags (`tech_design`, `implementation`, `ci`, `review_findings`, `landed`, `verify_report`) tell the story.

## Runtime notes

- Agent containers need outbound access to GitHub, npm (the Playwright and Context7 MCP servers start through `npx`, pinned to `@playwright/mcp@0.0.83` and `@upstash/context7-mcp@1.0.31`) and the staging host.
- A run is billed to the card's assignee, or to the team member Flow picks.
- On a self-hosted Flow that GitHub cannot reach (a laptop, a private network), no webhooks arrive: CI gates then resolve through Flow's reconciliation sweep, 10–15 minutes after they are created, and every stage waits that long. Make Flow reachable from GitHub for instant gates.
- Agents reach a staging that runs on the same Docker host at `http://host.docker.internal:<port>`.
- Attach your stack's skills to Tech Design, Implementation and Code Review. The template bundles none.
- BMAD is off on every step on purpose, so keep it off. No step's instructions use it: turning it on only installs it into every session, and BMAD 7 replaces `epics.md` and `sprint-status.yaml` with a `tickets/` tree that the Planner does not read.
