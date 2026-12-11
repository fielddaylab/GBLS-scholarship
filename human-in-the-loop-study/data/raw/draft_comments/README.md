# Draft comments on the public review

Comments on *Game Based Library Services Public Draft* (Google Doc), pulled
2026-12-09 via the Drive API. **225 items from 15 comment authors**: 179
top-level comments and 46 replies.

## De-identification

Contributors are pseudonymised `C001`–`C015` in everything committed here,
matching how `rater_id` is handled for the online summary reviews. The
pseudonym → name/email mapping lives in `contributor_map.csv`, which is
**gitignored**: the analysis needs to know that one person left 116 comments
across 105 threads, not which person.

| file | committed | contents |
| --- | --- | --- |
| `comments.csv` | yes | one row per comment/reply: anchor text, comment text, functional role tags |
| `contributor_roles.csv` | yes | per-contributor volume, threads, timing |
| `contributor_table.csv` | yes | role + verified LIS connection per contributor |
| `contributor_map.csv` | **no** | pseudonym → name, email |

Rebuild with `analysis/24_pull_draft_comments.py` then
`analysis/25_contributor_affiliations.py`.

## Two exclusions to apply before counting

- **`C001` is an automated agent** (a Hermes service account, 2 comments). Not
  a human contributor; exclude from any participation or authorship count.
- **`C008` is anonymous** (5 comments). The Drive API returns no identity, so
  these cannot be attributed to a person at all.

## Affiliations are verified, not inferred

Every LIS role in `contributor_table.csv` was checked against an institutional
directory, published staff listing or professional profile, and the source is
recorded in `affiliation_evidence`. **Email domain was not used as evidence.**
It would have been wrong in both directions here: two contributors on personal
gmail addresses hold library posts (a university games-and-education librarian,
and a school librarian), while a `wisc.edu` address on its own establishes
nothing about an LIS role.

Entries that could not be confirmed carry `affiliation_verified=0`.

## What the table shows

**12 of 14 human contributors (86%) hold a verified library or LIS role.** By
sector:

| sector | people | comments |
| --- | --- | --- |
| LIS school (faculty, doctoral, students) | 4 | 137 |
| academic library | 3 | 16 |
| public library | 2 | 32 |
| state library agency | 2 | 19 |
| university research lab (project lead) | 1 | 13 |
| school library | 1 | 1 |
| unknown (anonymous) | 1 | 5 |

Comment volume is heavily skewed: **one LIS faculty member accounts for 116 of
225 items (52%)**, and the top three contributors account for 71%. Any claim
about "community review" should state that distribution rather than the
headcount.

The `contribution_mix` column records what kind of comments each person left
(citation, structure, definition, correction, practitioner experience, …) from
keyword heuristics over the comment text. Those tags are crude by construction,
and the full text is committed so they can be re-coded properly.
