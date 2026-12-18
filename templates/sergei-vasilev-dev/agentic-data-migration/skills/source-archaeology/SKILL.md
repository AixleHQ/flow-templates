---
name: source-archaeology
description: How to find where the legacy application writes, validates, computes and reads a value, how to check it against the masked data copy and the profile, and how to cite it. Use in Analysis, Build and Review whenever a mapping line or a justification needs evidence.
---

# Source archaeology

Before saying where a legacy value goes, find where legacy writes it, what reads it, and what the data really holds.

## The masked copy

When `MASKED_COPY` is set, the step has a read-only file of the legacy tables under `/workspace/assets/` (a DuckDB or SQLite file, or a folder of Parquet; `MIGRATION_DOC` says which and how it was masked). Personal columns are masked in ways that keep what analysis needs: equal values stay equal (duplicates and merges can be counted), shapes keep length and punctuation, ids, links, codes, statuses, dates, amounts and free texts that are not personal are real.
- Use it for counts, distributions, formats, orphans and joins across tables: how many classes point at an unpublished location, how many links lack a scheme, how many people share an email inside a partition, which coded values a database really uses.
- Report aggregates and shapes (`412 rows, pattern 999-999-9999`), never row dumps. **Fixtures stay synthetic**: do not copy rows from the masked file into tests.
- When the file is not attached, say so and work from the profile files; end with the precise SQL you would run so a person can answer it from the real data.

## Method for one value

1. **Writers.** Grep the column in the legacy code, then open the record or model class. Setters, pre-save hooks, listeners and form validators define the domain of the value.
2. **Readers.** Reports, emails, receipts, exports, certificates. A value read only by an export may be droppable; a value used in money, eligibility or a legal document is not.
3. **Per-site differences.** Look under each site's or deployment's configuration and under plugins that add tables or columns: that is why some databases have columns others lack.
4. **What the data holds.** Query the masked copy for the real distribution, formats and joins; use the profile files for snapshot-level aggregates.
5. **Conclusion.** `table.column -> transform -> target`, with `file:function` evidence and the query result. If code and data disagree, say so: trust the data for what exists and the code for what it means. Use `git log -p` on a configuration or a record to see when a rule changed.

## Citing

- Code: `path/to/Record.php:getEndTime`. File and function; never paste more than ten lines.
- Data: `masked copy: <db> <table> <column>, 422 https, 9 no scheme`, with the query when it is not obvious.
- Never quote a value from a configuration file that looks like a login, key, token or password.

## Traps to check on every project

- A legacy word for one thing is often the target's word for another (a "course" that is really a dated session). Establish the unit of each entity before mapping it.
- Lookup ids differ per database: map by (domain, database, value).
- `calc_*`, `total_*` and other cached columns are often wrong: recompute, never copy.
- Email and name are not identities: missing and shared values are common. Merge only inside a partition.
- Credentials and keys live in data and configuration: drop them, never quote them.
- Local wall-clock times versus server timestamps; zero dates; daylight-saving boundaries; the legacy server's time zone.
- Encoding: a column declared in one charset that holds another. Verify with the profile's mojibake check, not by eye.
- A clone of one site's data inside another's is not a second site's data.
- Placeholder dates far in the future are often products or templates, not sessions.
