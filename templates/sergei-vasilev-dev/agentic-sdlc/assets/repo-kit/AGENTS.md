# AGENTS.md

Binding instructions for every agent that works in this repository. The delivery pipeline reads the sections below by their headings: keep the headings, fill in the content. A section that does not apply says so in one line.

## Project

<!-- Two or three sentences: what the product is, the stack, where the code lives. -->

## Commands

Agents run in a container with no Docker and about 4 GiB of memory. One out-of-memory kill ends the session, so every command here must fit: no whole-repository lint, no parallel heavy jobs.

### Setup

<!-- How to install dependencies in a fresh checkout, one command per line. -->

```bash
# example: corepack enable && pnpm install --frozen-lockfile
# example: uv sync --locked
```

### Fast checks

Run before every push, on the files the branch changed. One line per area: the paths it covers, then the commands, in order. `<files>` stands for the changed files of that area.

| Area | Paths | Commands |
|---|---|---|
| <!-- backend --> | <!-- `backend/**` --> | <!-- `uv run ruff check <files>` · `uv run mypy <files>` · `uv run pytest <test files of every module you changed>` --> |
| <!-- frontend --> | <!-- `web/**` --> | <!-- `pnpm typecheck` · `pnpm exec eslint --max-warnings 0 <files>` · `pnpm exec vitest related --run <files>` · `pnpm exec prettier --check <files>` --> |

Memory limits for these commands: <!-- for example NODE_OPTIONS=--max-old-space-size=2048 -->

### Local e2e

<!-- Optional. How to run a few end-to-end spec files without Docker, the time it takes, and what each exit code means. Delete the section body and write "none" when there is no local run. -->

### Regenerate

<!-- Optional. Generated files and the one command that regenerates them on a merge result, for example: `lib/api/openapi.yaml`, `lib/api/schema.d.ts` ← `make gen-api`. -->

### Full suite

<!-- What CI runs. Agents never run the full suite as evidence; this is for reference. The required pull-request check is named: `ci`. -->

## Testing strategy

Prove behaviour at the lowest level that can prove it. The browser suite does not grow with the stories.

| Level | Proves | Lives in |
|---|---|---|
| Unit / component | states, validation, role-dependent controls, copy, formatting | <!-- path --> |
| API / integration | endpoints, authorisation, data isolation, persistence | <!-- path --> |
| End-to-end (browser) | only journeys across screens, routing and redirects, browser-only behaviour | <!-- path --> |

Acceptance of a story is the Verify walk on staging, not a new end-to-end spec.

Keep one test file per module or feature, next to the code it proves. A single shared test file is a file every story edits: the Planner then sees every pair of stories collide on it and releases one at a time.

## Merge rules

- **Union-merged files** (both sides' lines are kept; listed in `.gitattributes` with `merge=union`; excluded from any formatter that rewrites a whole table, such as Prettier on Markdown): <!-- docs/design/decisions.md -->
- **Generated files** (never a collision; regenerate on the merge result with the `### Regenerate` command, never take a side): <!-- none -->
- **Migrations**: two branches that each add a migration to the same module do not collide; whoever merges second renumbers. Never edit a migration that is on the integration branch.
- **Lockfiles** count as files: two branches that change the same lockfile collide.

## Guardrails

<!-- Rules a change must never break. Code Review treats a breach as blocking. Examples: every query on account data is scoped to the current account; no secrets in commits; English-only copy; WCAG 2.1 AA on new UI. -->

## Review checklist

<!-- Stack-specific blocking findings for Code Review. Examples:
- a model change without its migration;
- a view or endpoint without the authorisation check the roles matrix requires;
- raw SQL with interpolated input;
- an N+1 query on a list endpoint;
- a hard-coded colour instead of a design token. -->

## UI rules

<!-- Where the design rules live (the delivery pipeline's DESIGN_DOC, for example docs/design/DESIGN.md) and the shared component directory. -->

## Conventions

<!-- Branch names, commit style, merge method, anything else agents must follow. -->
