# Data

Reviewer ratings for the GBLS summary and taxonomy study.

```
data/raw/      the complete verbatim export -- never modified
data/clean/    the analysis dataset, built from raw by analysis/00_clean_data.py
```

`raw/` is the record of what reviewers actually submitted, including every row
the analysis later excludes. `clean/` is derived and disposable: delete it and
`python3 analysis/00_clean_data.py` rebuilds it exactly.

## Provenance

Exported **2026-12-08** from the Render production SQLite database
(`/mnt/persistent/database.sqlite`) via an online backup, so the running app
was never interrupted; `PRAGMA integrity_check` returned `ok`.

Raw counts: 50 user accounts, **189 summary reviews**, **414 article codings**,
535 queue assignments.

## Pseudonymisation

Human raters are `R01`…`R14`, assigned by ascending user id and stable across
every file and both directories. `R00_TEST` is the project lead's test account,
kept separate so its exclusion is visible rather than silent. The three AI
accounts are named openly (`AI_QWEN37B`, `AI_HAIKU45`, `AI_SONNET35`) because
which model produced a coding is a finding, not personal data. No names, emails
or affiliations appear anywhere in these files.

## `raw/` — the complete export

| file | rows | notes |
| --- | --- | --- |
| `summary_reviews.csv` | 189 | includes `is_archived` and the 20 `R00_TEST` rows |
| `article_codings.csv` | 414 | 187 human + 227 AI; `codes_json` holds the raw facet object |
| `user_article_queue.csv` | 535 | what each rater was *assigned*, rated or not — the denominator for completion rates |
| `articles.csv` | 227 | every article file on disk, with `queueable`, `has_summary`, assignment and rating counts |
| `raters.csv` | 31 | per-rater review / coding / queue counts and account dates |
| `comment_themes.csv` | 117 | hand-assigned themes for the 73 free-text notes |

`articles.csv` covers all 227 article files, not just the rated ones, so
coverage can be computed against the real corpus. `queueable=1` marks the **198
articles eligible for assignment** (both a `.json` and a `.pdf` present, the
condition `listQueueableArticles()` enforces); all 198 have a summary.

### Generated subdirectories under `raw/`

| directory | committed? | contents |
| --- | --- | --- |
| [`ai_ratings/`](raw/ai_ratings/README.md) | **yes, compressed** | 5,880 machine audit ratings — **not reproducible**, they are paid API calls |
| `negative_controls/` | manifest only | 30 seeded corruptions; regenerate with `analysis/08_make_negative_controls.py --seed 7` |
| `paired_summaries/` | manifest only | 82 weak/strong pairs; regenerate with `analysis/07_extract_paired_summaries.py` from git history |

The asymmetry is deliberate. The controls and pairs are deterministic — a fixed
seed and git history reproduce them exactly, so committing the text would be
duplication. The AI ratings cannot be reproduced: they are calls against a
hosted model that will change, so the recorded responses are the only durable
record of what was measured. See
[`raw/ai_ratings/README.md`](raw/ai_ratings/README.md).

## `clean/` — the analysis dataset

| file | rows | notes |
| --- | --- | --- |
| `summary_reviews.csv` | 167 | human only; `exclude_primary=1` on the 13 confounded rows |
| `summary_reviews_ai.csv` | 2 | AI reviews, kept separate |
| `article_codings.csv` | 167 | human only |
| `article_codings_ai.csv` | 227 | the Qwen3.7b coder |
| `coding_values_long.csv` | — | one row per (coding, facet, value) |
| `articles.csv` | 227 | plus `n_human_reviews_primary` and `usable_for_review_irr` |
| `comment_themes.csv` | — | themes on retained reviews |
| `exclusions.csv` | 53 | **one row per dropped rating, with the rule and the reason** |

The `confound` and `exclude_primary` columns mean no analysis has to re-derive
the exclusion logic, and `exclusions.csv` makes every dropped row auditable.

## Deleted test data

The project lead submitted 20 reviews and 20 codings while building the
instrument (2026-06-26 to 2026-10-08) and confirmed on 2026-12-08 that they
were tests, not ratings. They were deleted from production that day (189 → 169
reviews, 414 → 394 codings). **They are preserved here in `raw/` as
`R00_TEST`** so the record is complete, and excluded by rule `R1`. Ten articles
lost their only human rating as a result and returned to the unrated pool.

## How summaries were assigned

From `site/server.mjs`: `pickUnseen()` calls
`shuffled(all.filter(not already queued)).slice(0, n)` with a Fisher-Yates
shuffle over `Math.random()` — **uniform random sampling without replacement,
per rater**. A new rater is seeded with 20 (`QUEUE_INITIAL`); completing all of
them unlocks 5 more (`QUEUE_STEP`). Draws are independent across raters, so
nothing balances coverage or targets a number of raters per article. Overlap is
incidental. See `results/README.md` §1 for the test of this against the
observed pattern.

## Coverage

Human summary ratings per article, over the 198 eligible articles
(primary analysis set):

| ratings | articles |
| --- | --- |
| 0 | 85 |
| 1 | 80 |
| 2 | 27 |
| 3+ | 6 |

Only **33 articles have the two or more ratings** that agreement statistics
require. The shortfall is idle queues, not slow raters: 13 accounts hold a
20-article queue and submitted nothing.

## The overall quality scale

A five-point ordinal rubric with named levels, from the review UI
(`site/public/app.js`, `renderOverallQualityForm`):

| score | label | definition |
| --- | --- | --- |
| 1 | Unusable | Substantially misrepresents the article; should not be used as a basis for understanding the source. |
| 2 | Poor | Captures some aspects but contains significant errors, distortions or missing information. |
| 3 | Adequate | Generally accurate overview of the main points, but omits important detail, nuance or context. |
| 4 | Good | Accurately captures the major arguments, methods, findings and implications, with minor omissions. |
| 5 | Excellent | Highly accurate, comprehensive and clear; an effective stand-in for reading the full article. |

The three rubric dimensions (`accuracy`, `coverage`, `clarity`) use the same
1–5 range with their own level definitions, in
`site/public/summary_quality_rubric.md`. Rubric `gbls_summary_quality` version
`2.0.0` on every human review.
