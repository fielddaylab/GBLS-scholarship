# Data

Reviewer ratings exported from the live application database on **2026-12-08**,
pseudonymised. This is the input to everything in `../analysis`.

## Provenance

Source: the Render production SQLite database (`/mnt/persistent/database.sqlite`),
pulled via an online backup so the running app was never interrupted;
`PRAGMA integrity_check` returned `ok`.

Counts at export: 50 user accounts, 169 summary reviews, 394 article codings.

## Pseudonymisation

Human raters appear as `R01`…`R14`, assigned by ascending user id and stable
across all files. The three AI accounts are named openly (`AI_QWEN37B`,
`AI_HAIKU45`, `AI_SONNET35`) because which model produced a coding is a
finding, not personal data. No names, emails or affiliations are included.

## Deleted test data

The project lead (user id 1) submitted 20 summary reviews and 20 codings while
testing the instrument between 2026-06-26 and 2026-10-08, and confirmed on
2026-12-08 that they were tests rather than real ratings. They were deleted from
the production database that day (189 → 169 reviews, 414 → 394 codings) and so
are absent from these files. Ten articles lost their only human rating as a
result and returned to the unreviewed pool.

## Files

### `summary_reviews.csv` — 169 rows, one per review
| column | notes |
| --- | --- |
| `review_id` | application primary key |
| `rater_id` | `R01`–`R14`, or an `AI_*` account |
| `is_ai` | `1` for the AI accounts |
| `article_id` | Zotero-style citation key, joins to `articles.csv` |
| `overall` | 1–5 overall quality rating (see scale below) |
| `accuracy`, `coverage`, `clarity` | 1–5 rubric dimensions; blank on the two AI rows |
| `rubric_id`, `rubric_version` | `gbls_summary_quality`, `2.0.0` for all human rows |
| `created_at` | UTC |
| `note` | free text; newlines flattened to spaces. 73 of the human rows carry one |

### `article_codings.csv` — 394 rows, one per coding
`codes_json` holds the raw facet → values object. `had_issues` is the coder's
"this article had problems" flag. Human rows carry the eight shared facets; the
227 AI rows additionally carry `Conceptual_Theme`, `Evidence_Confidence` and
`Service_Conditions_Addressed`, which no human instrument ever presented.

### `coding_values_long.csv`
The same codings exploded to one row per `(coding, facet, value)` — convenient
for frequency counts without parsing JSON.

### `articles.csv`
One row per article touched by a rating: majority human `Source_Type` (falling
back to the AI coding where no human coded it), and the human review and coding
counts.

### `comment_themes.csv`
Hand-assigned themes for the 73 free-text review notes, keyed by
`(article_id, rater_id)`. A note may carry several themes. `valence` marks
whether the theme is praise or criticism. Assigned by a single reader and not
double-coded, so no reliability estimate attaches to the theme assignment
itself.

### `raters.csv`
Per-rater activity counts and first/last activity dates.

## The overall quality scale

A five-point ordinal rubric with named levels, as presented in the review UI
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
`site/public/summary_quality_rubric.md`.

## Coverage limits

Of the 120 articles with at least one human review, only 36 have two or more.
Agreement cannot be computed on singly-rated articles, so every reliability
figure in `../results` rests on that overlap set.
