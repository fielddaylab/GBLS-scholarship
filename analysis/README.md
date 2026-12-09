# Analysis

Reliability and comment analysis for the GBLS reviewer study. Pure Python 3
standard library — no numpy, pandas or scipy.

```sh
cd analysis

# Phase 1 -- human ratings. Run 00 first; the rest read data/clean.
python3 00_clean_data.py                  # REQUIRED FIRST: data/raw -> data/clean
python3 01_summary_quality_reliability.py
python3 02_taxonomy_reliability.py
python3 03_comment_themes.py
python3 04_sampling_and_coverage.py

# Design and planning -- no new data needed
python3 05_power_and_design.py
python3 06_lowdata_strategies.py
python3 11_model_provenance.py

# Phase 2 -- machine audit. 07 and 08 build the stimuli, 09 calls the model,
# 10 analyses the result. 09 is the only script that costs money.
python3 07_extract_paired_summaries.py
python3 08_make_negative_controls.py --n 30 --seed 7
python3 09_ai_rate_summaries.py --base-url http://10.130.0.208:8000/v1 \
    --model class:code.paid.deepseek --items all --reps 5 --variant all \
    --workers 8 --max-tokens 4000
python3 10_analyse_ai_ratings.py
```

`00_clean_data.py` is not optional — the other scripts read `../data/clean` and
will tell you to run it if that directory is missing.

## Data flow

```
data/raw/      verbatim pseudonymised export, 189 reviews + 414 codings
               (includes rows the analysis excludes; never modified)
    |
    |  00_clean_data.py   applies exclusion rules, writes a ledger
    v
data/clean/    154 primary reviews + 13 flagged, 167 human codings,
               227 AI codings, exclusions.csv
    |
    |  01-04
    v
results/       coefficients and the written report
```

## Files

| file | what it does |
| --- | --- |
| `00_clean_data.py` | Builds `data/clean` from `data/raw`. Owns every exclusion rule and writes `data/clean/exclusions.csv` — one row per dropped rating with a reason. |
| `irr.py` | Reliability statistics: Krippendorff's alpha (nominal / ordinal / interval / set-distance), Gwet's AC1, ICC(1) and ICC(1,k), article-level bootstrap CIs, permutation tests. |
| `load.py` | Reads `data/clean`. Chooses which flagged rows an analysis sees; does not itself drop data. |
| `01_summary_quality_reliability.py` | Scale description, reliability of the 1–5 score and its three dimensions, cut-by-cut agreement, six alternative scale collapses. |
| `02_taxonomy_reliability.py` | Per-facet reliability, multi-select vs single-label test, AI coder vs humans, `had_issues` validity. |
| `03_comment_themes.py` | Theme-score association, fabrication vs omission, genre effect, and what the exclusions removed. |
| `04_sampling_and_coverage.py` | Assignment mechanism vs a random-draw model, rating-count ladder, and whether the double-rated subset is representative. |
| `08_make_negative_controls.py` | Builds seeded corruptions with known ground truth, so sensitivity can be measured at all. Deterministic, no model in the loop. |
| `09_ai_rate_summaries.py` | Rates summaries with an LLM auditor through the human rubric verbatim. OpenAI-compatible; repetitions and prompt variants are first-class. |
| `10_analyse_ai_ratings.py` | Analyses the audit run in four steps, deliberately ordered: self-consistency, control sensitivity, discriminant validity, then human agreement **beside the degenerate baselines**. |
| `12_publish_articles.py` | Builds article JSON from coded markdown and rebuilds the site indexes. Refuses to overwrite rated summaries without --force. |
| `13_double_code_comments.py` | Independent second coding of the reviewer comments, for inter-coder reliability. |
| `14_comment_coding_agreement.py` | Per-theme agreement between the two codings. Reports per-theme, not one headline kappa. |
| **`15_check_source_texts.py`** | **INTAKE GATE. Rejects unreadable source text before a model sees it. Run before every generation pass.** |
| `16_generate_round3.py` | Round-3 genre-aware generation via `class:gbls-summary`. Classifies genre first, then permits only the sections that genre warrants. |
| `17_audit_round3_opus.py` | Stage-2 repair audit of round-3 summaries. Removes unsupported claims and downgrades over-strong attribution; does NOT grade quality. |
| `11_model_provenance.py` | Recovers which model generated each arm and flags auditors that share a family with it. |
| `05_power_and_design.py` | Forward-looking: what the trivial baselines score, how much more human review is worth collecting, and the sample sizes Phases 2 and 3 require. Reproduces every figure in `results/METHOD.md`. |
| `06_lowdata_strategies.py` | What is claimable when no more human data is available: the AI-human sample asymmetry, the leave-one-out substitution benchmark, negative-control power, the Phase 3 pivot, and Bayesian posteriors. Reproduces `results/LOW_DATA_STRATEGY.md`. |

## Exclusion rules

Applied by `00_clean_data.py`, in order. Hard exclusions drop the row; flags
keep it with `exclude_primary=1` so a sensitivity analysis can restore it.

| rule | n | type |
| --- | --- | --- |
| `R1_instrument_test` | 40 | hard — the project lead's tests, deleted from production 2026-12-08 |
| `R2_archived` | 0 | hard — app-level `is_archived` |
| `R3_ai_rater` | — | split into `*_ai.csv`, not dropped; the AI is a comparison condition |
| `R4_no_overall_score` | 0 | hard — cannot enter a reliability calculation |
| `R5_rater_could_not_judge` | 9 | flag — rater says they could not evaluate the summary against the source |
| `R6_rater_not_independent` | 4 | flag — rater authored or is an expert on the source |

Switching between the two sets:

```python
load_reviews()                      # primary: 154 reviews
load_reviews(include_flagged=True)  # sensitivity: 167 reviews
```

Reviews whose only confound is an out-of-scope citation-metadata complaint are
**kept**. All six come from one rater, so dropping them would remove that
rater's voice and skew the rater mix — a worse distortion than the one it
would fix. They carry `confound=out_of_scope_complaint`.

## Method notes

**Two coefficients, on purpose.** Krippendorff's alpha estimates chance
agreement from the observed marginal distribution. When 89% of ratings are 4 or
5, expected agreement approaches observed agreement and alpha collapses toward
zero even where raters almost never disagree. Gwet's AC1 estimates chance
agreement from the propensity to answer at random instead, and is stable under
that skew. Where the two diverge the report says which one is load-bearing and
why; neither is quoted alone when the marginals are lopsided.

**Set distance for multi-select.** Several taxonomy facets accept multiple
values, so demanding an identical set would score two coders who both picked
`learning_and_literacy` as being in total disagreement because one added a
second value. `D_JACCARD` credits partial overlap. The nominal (exact-set)
figure is reported alongside it so the gap is visible.

**Items, not ratings, are the bootstrap unit.** Resampling individual ratings
would destroy the within-article dependence that is the object of study, so
`bootstrap_ci` resamples whole articles.

**Permutation rather than t-tests.** The scores are ordinal, bounded and
heavily skewed, and the subgroups are small. `permutation_subset_test` compares
a theme against the commented-review corpus it was drawn from, not against the
overall mean, so themes are compared with like.

**Determinism.** Every random procedure takes a fixed seed, and any set of
string keys is `sorted()` before it reaches a shuffle. Python randomises string
hashing per process, so an unsorted set would feed the permutation test a
different pool order on each run and the p-value would wobble. Verified: the
scripts produce byte-identical statistics under `PYTHONHASHSEED` 0, 1, 42 and
999.

## The baselines are not optional

`10_analyse_ai_ratings.py` reports every agreement coefficient next to three
degenerate raters: constant "acceptable", constant "not acceptable", and a
base-rate-weighted coin. **This is the single most important thing in the
analysis**, and it is why the Phase 2 result is trustworthy.

On this corpus 89% of human ratings are "acceptable", so:

| rater | AC1 vs humans |
| --- | --- |
| constant "acceptable" | **0.877** |
| base-rate weighted coin | **0.677** |
| best real auditor variant | **0.632** |
| human-human ceiling | 0.757 |

Reported alone, 0.632 against a 0.757 ceiling reads as near-equivalence.
Reported beside the baselines it is a failure. **Never quote a chance-corrected
agreement coefficient from a skewed corpus without the degenerate comparators.**

Three independent validity checks disagreed with each other here — control
sensitivity strong, discriminant validity strong, human agreement absent. Any
one of them alone would have given the wrong answer.

## Data caveats that bound every number here

- Only **33 articles carry two or more primary-set ratings** out of 198
  eligible. Every reliability coefficient rests on that overlap set, which is
  why the confidence intervals are wide. Treat point estimates as indicative.
- **The overlap set is not a random subsample.** Assignment was random, but
  completion was not: 13 accounts hold a queue and submitted nothing. The
  double-rated subset is ~16 points less scholarly than the unrated remainder
  (p = 0.090), and non-scholarly sources draw more disagreement — so the
  coefficients are a floor, measured on the harder end of the corpus.
- The AI rows carry three facets (`Conceptual_Theme`, `Evidence_Confidence`,
  `Service_Conditions_Addressed`) that no human instrument ever presented. They
  are excluded from all agreement statistics; see `AI_ONLY_FACETS` in
  `load.py`.
- Comment themes in `data/raw/comment_themes.csv` were assigned by one reader
  over all 73 notes. They have not themselves been double-coded, so the theme
  assignment carries no reliability estimate.
