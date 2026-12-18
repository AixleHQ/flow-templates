# Design rules

<!-- The UI rulebook the pipeline reads (DESIGN_DOC). Tech Design maps stories to screens here, Design draws missing screens from these rules, Code Review and Verify check against them. Agents find sections by their headings. Mark a rule nobody has confirmed yet as **Proposed**. -->

## Tokens

<!-- Colours, spacing, radii, shadows, type scale — by token name. Every colour in the product comes from a token. -->

## Layouts

<!-- Page shells, grids, breakpoints (the pipeline checks 1440, 768 and 375 px). -->

## Components

<!-- The shared components and where they live in the code. A screen uses these, never look-alikes. -->

## Patterns

<!-- Lists with filters, forms, dialogs, empty states, destructive actions… -->

## Copy and formats

<!-- Voice, dates, times, money, numbers, a select shows its option's label never its value. -->

## Accessibility

<!-- The target (for example WCAG 2.1 AA), focus, labels, contrast. -->

## Known defects

<!-- Defects of the current UI or the reference that must never be copied into new screens. -->

## Screens by route

| Route | Screen | Status | Reference |
|---|---|---|---|
| <!-- /login --> | <!-- Sign in --> | <!-- designed / partly / missing --> | <!-- URL or file --> |

## Decisions

Confirmed decisions live in `decisions.md` next to this file, one per line, newest first. A decision there overrides a **Proposed** rule here.
