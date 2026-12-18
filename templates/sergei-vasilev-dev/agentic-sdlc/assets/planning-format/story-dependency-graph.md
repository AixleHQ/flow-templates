# Story dependency graph

Edge `A → B` means B depends on A. One row per edge; a story with no dependency has one row with an empty `depends_on`. The Planner parses the CSV block below and never re-derives it from `epics.md`.

```csv
story,depends_on,cross_epic
1.1,,false
1.2,1.1,false
```

## Waves

1. 1.1
2. 1.2

## Critical path

1.1 → 1.2

## Keystones

| Story | Transitive dependants |
|---|---|
| 1.1 | 1 |

Verified acyclic.
