# Setup

The install creates the board, the agents, the workflows and the config items,
and leaves every trigger **inactive**. Work through the checklist in this order.

## 1. Attach the repository

The template needs one repository, `app`: the application the pipeline builds.
Connect GitHub for the project (the agents use `gh` for pull requests, checks
and runs) and attach the repository with **write** access — Implementation
pushes branches and opens pull requests, Merge and deploy pushes to the staging
branch, and Verify merges accepted pull requests when the merge policy is
`agent`.

Then check the install settings against the repository:

- the integration branch and the staging branch exist and are protected the way
  you want (agents never push to the integration branch directly);
- `CI_CHECK_NAME` is the GitHub Actions workflow (or check) that runs on pull
  requests, and `STAGING_DEPLOY_WORKFLOW` is the one that deploys the staging
  branch;
- `STAGING_BASE_URL` + `HEALTH_PATH` answer 200.

## 2. Add the secrets

`UAT_PASSWORD` and `UAT_ADMIN_PASSWORD` are the passwords of the two test users
Verify signs in as (`UAT_LOGIN`, `UAT_ADMIN_LOGIN`); Design uses the same
accounts to read the current screens on staging when `DESIGN_SOURCE` is unset.
Both accounts must exist on staging. A product with more roles gets more pairs,
added as config items named `UAT_<ROLE>_LOGIN` / `UAT_<ROLE>_PASSWORD` and
attached to the Verify step and the first Design step.

## 3. Add the agent members

A card entering an automated column **without an assignee never starts a run**.
Add the agent users (the identities whose credentials pay for runs) as members
of the project; the Planner, Scope Change and Chat Intake assign cards to them
round-robin, read from the board.

## 4. Decide the optional config items

Each is `unset` until you change it; the workflows behave sensibly without them.

| Config item | Set it when |
|---|---|
| `SPEC_PATH` | you keep a product spec / PRD in the repository. Scope Change edits it through pull requests; Merge and deploy files `Spec update:` cards when staging drifts from it. |
| `PLANNING_DIR` | you want a [BMad Method](https://github.com/bmad-code-org/BMAD-METHOD) ticket tree (`initiative-<slug>/` with epics, stories and their `after` dependencies). Run **Plan Bootstrap** once: it adopts the tree a **PRD Discovery** run saved (start it with those files as input assets) or builds one from the spec. The Planner then also releases the stories whose prerequisites are done; Implementation and Verify mark their status. |
| `DESIGN_SOURCE` | you have a UI contract: a `DESIGN.md` path, a Figma file, or the URL of a deployed reference front. Design and Verify compare against it. |
| `ESCALATION_CHANNEL`, `INTAKE_CHANNEL` | you connect Slack or Teams. Agents escalate to the first; Chat Intake listens on the second for messages containing `triage`, and the progress report and the unblock digest land there — so answers to the digest come back through Chat Intake. |
| `PR_MERGE_POLICY` | `human` if people, not Verify, merge accepted pull requests. With `PLANNING_DIR` set, whoever merges then also marks the story `done` in the ticket tree (`tickets.py mark <tree> <E.S> done`). |
| `PAGES` | you want something other than `publish`. `review` moves the design review of drawn screens onto the page: a project member's **Looks good** there sends the card to Implementation, **Needs changes** runs Design again with the notes; a visitor's notes count, a visitor's verdict does not. `off` turns pages off. Pages also need **Allow pages in this project** under **Interactive pages** in the project's settings. |
| `REVIEW_SCOPE` | you want people to approve more or fewer drawn screens than the default `large`. Tech Design sizes every card: **small** (a state, copy, a field in an existing component — never drawn), **medium** (a new section, panel or dialog, or a new way to interact such as editing in place, built from existing components), **large** (a new screen, flow or navigation, a new pattern or component, or anything showing money, permissions, legal copy or personal data). `large`: only large cards wait for a review; `medium`: medium and large; `none`: nothing waits. Screens below the scope are still drawn and published, and each decision an agent took alone is listed under **Decided without you** in the progress report. |

The product owner and delivery lead names you entered at install are baked into
the texts; change them by editing the step instructions.

## 5. Connect chat (optional)

Skip this section to run on the board alone. Otherwise connect Slack or Teams,
invite the bot to the intake channel, and put the channel ids into
`INTAKE_CHANNEL` and `ESCALATION_CHANNEL`. The template ships no chat trigger
(it would have to name one provider and make it a required integration), so
add one: a **chat** trigger for the **Chat Intake** workflow, your provider,
the intake channel, filter *text contains* `triage`, subject policy *none*.
Tell the team that answers to escalations and to the digest reach a card only
when said with that word or when a person moves the card.

## 6. Turn on the triggers

Switch the eight column triggers to automatic first (Needs Planning, Tech
Design, Design, Implementation, CI check, Code Review, Merge and deploy to
staging, Verify). Leave the four Task Q&A column triggers (Backlog, Blocked,
Human-gated, After Deploy) manual: they are the run button on a card. Then the
Planner schedule. Progress Report and Unblock Digest work without chat (they
deliver on the board); Chat Intake only once you added its trigger. Adjust the schedules' cron and time zone to your
working hours — they install in UTC.

## 7. First run

Create a card in **Backlog** with a title, a description that states what is
wanted and how you would know it is done, and, if you use a tracker, the ticket
key at the start of the title. The next Planner cycle releases it into Tech
Design. Or run **Task Q&A** on it first to see what the analyst makes of it.

## Runtime notes

- Agent containers need outbound access to GitHub, to `npm` (the Playwright
  and Context7 MCP servers start through `npx`, pinned to
  `@playwright/mcp@0.0.83` and `@upstash/context7-mcp@1.0.31`), and to the
  staging host.
- A run is billed to the card's assignee.
- Attach stack-specific skills to Tech Design, Implementation and Code Review;
  the template ships none.
- BMad is on for the steps that use the ticket tree (Planner, Scope Change,
  Implementation, Verify, Progress Report, Plan Bootstrap): Flow installs it in
  each of their sessions first, which takes about 20 seconds and needs GitHub
  access from the container.

## Upgrading from version 2

Version 2 planned with `epics.md`, `story-dependency-graph.md` and
`sprint-status.yaml` in `PLANNING_DIR`; version 3 reads none of them. Run
**Plan Bootstrap** once after the upgrade: it builds the ticket tree from those
files and the spec, carries each story's status over, deletes the old files in
its pull request and lists every story whose id changed. Cards already on the
board keep their titles; rename the ones the list names.

Version 3 also sizes cards. In version 2 every screen Design drew waited for a
person; now, with the default `REVIEW_SCOPE` `large`, only large cards wait and
medium ones are built from the drawn screens. Set `REVIEW_SCOPE` to `medium` to
keep reviewing those too. Cards already in Design or Human-gated with
`design-review` finish their review as before.
