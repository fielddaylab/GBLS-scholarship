# Repository and process reorganisation — proposal

Written 2026-12-11 at David's request: *"It should act as an easy to read
process for documenting the process and continuing to update and publish the
living lit review as well as at least one study on the reliability of the
methods used. Please propose any cleanup and reorganizing."*

**Nothing in this document has been applied.** Every item is reversible and
scoped, and the destructive ones are separated from the safe ones.

---

## What the repository is actually trying to be

Three products share one tree, and the tree does not say so:

1. **The living literature review** — `3_outputs/manuscript.md`, published via
   mkdocs to GitHub Pages, continuously revised from community comments.
2. **A methods-reliability study** — can machine-generated summaries be trusted,
   and can a machine judge replace a human rater? 154 human ratings, 12,007
   machine calls, a pre-registered negative result.
3. **A rating web application** — `site/`, a Node app with its own database,
   auth, and Docker deployment.

These have different audiences, different lifecycles, and different reasons to
exist. A reader arriving at the repository cannot tell which is which, and the
three are interleaved at every level.

---

## Measured problems

### 1. The git history is 335 MB because every PDF is committed twice

| what | size |
| --- | --- |
| `site/` tracked | **522 MB** |
| `0_human_sources/` tracked | **389 MB** |
| git pack on disk | **335 MB** |
| tracked files | **7,810** |

**227 PDFs exist under `site/public/data/articles/` and 228 under
`0_human_sources/source_texts/`. They are the same documents.** The site copies
account for **361 MB**. Cloning this repository means downloading the entire
source corpus twice.

### 2. `node_modules` is committed

**1,403 files, 33 MB**, including `sqlite3.c` at 9.2 MB. This is a build
artefact of the rating app and should never have been tracked.

### 3. Five article JSONs are 93 MB of PDF binary stored as JSON text

| file | size |
| --- | --- |
| `Q5AX7AWD.json` | **73.9 MB** |
| `M4BHEU53.json` | 9.1 MB |
| `6AY5Q2NZ.json` | 5.4 MB |
| `XNUZD28J.json` | 2.9 MB |
| `ZIM2KBT6.json` | 2.1 MB |

**All five are the broken-source articles** — the ones whose `sourceText` is raw
`%PDF` bytes because extraction failed silently. The 74 MB file is a 32 MB PDF
JSON-escaped. They are already flagged `usable=0` in
`results/source_text_gate.csv`, so the gate knows; the repository does not.

All article JSON totals **125 MB**, of which these five are 93 MB (75%).

### 4. Eleven markdown files in the root, four about one finished Zotero task

```
AUTH.md  DEPLOYMENT.md  DOCKER.md  PROJECT_ORGANIZATION.md  README.md
STRUCTURE.md  WEB_TESTING_GUIDE.md
ZOTERO_FINAL_ORGANIZATION_REPORT.md   ZOTERO_ORGANIZATION_COMPLETE.md
ZOTERO_ORGANIZATION_GUIDE.md          ZOTERO_SORTING_STATUS.md
```

The four `ZOTERO_*` files document a completed one-off sort — one marked
"COMPLETE ✓", another "FINAL REPORT ✅". `PROJECT_ORGANIZATION.md` and
`STRUCTURE.md` both claim to describe the layout and disagree with each other
and with the tree.

### 5. The 30 analysis scripts are a chronological log, not a pipeline

`00`–`29` with gaps at 19 and 20. The numbering records *when I wrote each
script*, not how the work runs. Three unrelated concerns are interleaved:

- **corpus pipeline** (generate, audit, publish): 12, 15, 16, 17, 23, 29
- **reliability study** (the paper): 00–11, 13, 14, 18, 21, 22
- **review maintenance** (comments into the document): 24, 25, 26, 27, 28

A new contributor asked to "re-run the pipeline" cannot tell which scripts that
means. `07` and `08` built an experiment arm that was later replaced; they
remain numbered as though still current.

### 6. `results/` holds 39 files mixing three kinds of thing

Analysis outputs (`*.csv`), paper sections (`METHOD.md`,
`LIMITATIONS_AND_FUTURE_WORK.md`), and process documents (`INTAKE_POLICY.md`,
`OVERNIGHT_PLAN_2026-12-09.md`). Three of them —
`NUMBERS_STUDY.md`, `GLOSSARY_SECTION.md`, `PRACTITIONER_CONSTRAINTS.md` — have
already been folded into the manuscript and are now duplicates with a
divergence risk.

---

## Proposed structure

```
README.md                  one page: what this is, the three products, how to run each
CONTRIBUTING.md            how to suggest an article, comment, or rate

review/                    PRODUCT 1 — the living literature review
  manuscript.md            the review itself
  CHANGELOG.md             what changed in each version, and why
  glossary.md              extracted, so terms can be revised without touching prose
  mkdocs.yml               site build
  comments/                reviewer comments and their dispositions

study/                     PRODUCT 2 — the methods-reliability study
  PAPER.md                 the study write-up
  METHOD.md
  LIMITATIONS.md
  figures/
  results/                 *.csv only — machine-readable outputs
  preregistration/         decision rules fixed before data existed

corpus/                    the shared evidence base
  sources/                 PDFs and extracted text (ONE copy)
  coded/                   per-article structured extractions
  reference_corpus/        the 2,305 harvested abstracts
  manifest.csv             one row per article: id, citation, genre, status, provenance

pipeline/                  the runnable process, named by STAGE not by date
  1_intake/                harvest, extract, gate       (15)
  2_generate/              genre-aware summarisation    (16)
  3_audit/                 fabrication repair           (17, 23)
  4_publish/               to the rating site           (12)
  5_review/                comments into the manuscript (24-28)
  6_qa/                    prose + provenance detection (29, 11)
  run.sh                   the whole thing, in order, with its gates

study_analysis/            the study's own scripts (00-11, 13, 14, 18, 21, 22)

app/                       PRODUCT 3 — the rating web application
  (contents of site/, with node_modules untracked)

archive/                   finished one-offs, kept for provenance
  zotero_organization/     the four ZOTERO_* documents
  superseded/              07, 08 and the Phase 3 design they served
```

**The single most valuable change is `pipeline/run.sh` with numbered stages.**
Right now the process exists only in commit messages and in my head. A stage
directory makes it legible, and `run.sh` makes it executable by someone else.

---

## Cleanup, in order of value over risk

### Safe, do first

| # | action | effect |
| --- | --- | --- |
| 1 | `git rm -r --cached site/node_modules`, add to `.gitignore` | −33 MB tracked, −1,403 files |
| 2 | Move the four `ZOTERO_*` files to `archive/zotero_organization/` | root 11 → 7 markdown files |
| 3 | Delete `PROJECT_ORGANIZATION.md` and `STRUCTURE.md`, fold the accurate parts into `README.md` | one description of the layout instead of three |
| 4 | Delete the three folded studies from `results/` | removes the divergence risk |
| 5 | Untrack `.playwright-mcp/`, `.kilo/`, `build/` | build artefacts |
| 6 | Write `pipeline/run.sh` and the stage directories as symlinks or thin wrappers | the process becomes runnable |

### Needs a decision

| # | action | why it needs you |
| --- | --- | --- |
| 7 | **Strip `sourceText` from the 5 broken article JSONs** (−93 MB) | They are unusable by the gate's own verdict and unrated by any human, so nothing is lost. But it edits published article records. |
| 8 | **Stop committing PDFs under `site/`; serve them from `corpus/sources/`** (−361 MB tracked) | Requires a change to how the rating app resolves a source file. One code change, large payoff. |
| 9 | **Rewrite history to drop the duplicate PDF blobs** (−~300 MB clone) | Rewrites commit SHAs. Everyone re-clones. Only worth it if clone size actually hurts; otherwise do 8 going forward and leave history alone. |
| 10 | Split `app/` into its own repository | Cleanest separation, but it has its own deploy config and CI, so it is a half-day of plumbing. |

### The study needs one thing it does not have

`study/PAPER.md` **does not exist.** The reliability study's findings are spread
across `JUDGE_SWEEP.md`, `FEWSHOT_SCALING.md`, `STATUS_SUMMARY.md`,
`LIMITATIONS_AND_FUTURE_WORK.md`, `QUALITY_CHECK_DISCOVERY.md` and
`METHOD.md` — six documents, no single narrative.

The material is strong enough to be one paper:

> Across 12,007 machine ratings, five models, three families, four prompt
> framings and out-of-sample threshold tuning, no LLM judge reproduced
> librarian acceptability judgements better than a one-line heuristic on source
> genre — while the same models detected source-checkable fabrication at 100%
> on seeded controls and removed 252 unsupported claims from 104 summaries.
> Machine auditors are usable as integrity screens and not as quality gates.

**That is the study David asked for, and it is already done. It just is not
assembled.** I would write `study/PAPER.md` next, before any file moves.

---

## What I would not do

- **Not rewrite git history** unless clone size is a real complaint. It
  invalidates every existing clone and the 335 MB is a one-time cost.
- **Not renumber the analysis scripts in place.** Commit messages, gbrain pages
  and this thread all reference them by number. Group them by directory and
  leave the filenames alone.
- **Not delete `1_coded_reference_corpus_articles/`** (2,305 files, 12 MB).
  It is the exhaustive frontier and will matter when the review expands.
- **Not touch the 113 rated article JSONs.** Their text is tied to 154 human
  ratings.

---

## Recommended order

1. `study/PAPER.md` — assemble the study that already exists
2. Safe cleanup items 1–6 — one commit each, each independently revertable
3. `pipeline/run.sh` — make the process executable
4. Decide on 7 and 8 — the 454 MB of duplication
5. Leave 9 and 10 until something actually hurts
