# Games-Based Library Services: a living literature review

This repository holds **three products**. They share an evidence base and
little else, so each has its own directory and its own entry point.

| | what it is | start here |
| --- | --- | --- |
| **1. The living review** | A continuously revised synthesis of the games-and-libraries literature, published to GitHub Pages | [`3_outputs/manuscript.md`](3_outputs/manuscript.md) |
| **2. The reliability study** | Can machine summaries be trusted, and can a machine judge replace a human rater? 154 expert ratings, 12,007 machine ratings, a pre-registered negative result | [`study/PAPER.md`](study/PAPER.md) |
| **3. The rating application** | The web app expert raters used to review summaries | [`docs/app/DEPLOYMENT.md`](docs/app/DEPLOYMENT.md) |

---

## The process, in one place

Everything that produces or updates the review runs through
[`pipeline/run.sh`](pipeline/run.sh), in six numbered stages:

```
pipeline/
  1_intake/     harvest -> extract -> GATE on readable text
  2_generate/   genre-aware summarisation
  3_audit/      fabrication detection and repair
  4_publish/    to the rating site
  5_review/     community comments -> manuscript
  6_qa/         prose and provenance detection
  run.sh        the whole thing, in order, with its gates
```

```bash
./pipeline/run.sh              # full run, stops at the first failing gate
./pipeline/run.sh --from 3     # resume at a stage
./pipeline/run.sh --dry-run    # show what would run
```

**The gates encode what went wrong before.** Stage 1 refuses to hand unreadable
source text to a generator; stage 4 refuses to overwrite a summary that carries
human ratings; stage 6 reports prose defects and never rewrites them. Each
refusal exists because the opposite once happened -- see [`study/PAPER.md`](study/PAPER.md)
section 6 for the eleven summaries that were invented from PDF container bytes.

Study reproduction is separate and lives in `study_analysis/`; see
[`study/PAPER.md`](study/PAPER.md) section 9.

---

## Repository map

```
3_outputs/         the review manuscript and built outputs
study/             PRODUCT 2 -- the reliability study
  PAPER.md            the study
  results/            machine-readable outputs (*.csv)
  preregistration/    decision rules fixed before the data existed
pipeline/          the runnable process (above)
study_analysis/    the study's own scripts, numbered 00-22

0_human_sources/   source PDFs, extracted text, meeting notes, rubrics
1_coded_gbls_corpus_articles/      per-article structured extractions
1_coded_reference_corpus_articles/ 2,305 harvested abstracts (expansion frontier)
2_calculated_metrics/              corpus metrics
data/              raw and cleaned research data
results/           analysis outputs and process documents
prompt_library/    the prompts each stage uses
site/              PRODUCT 3 -- the rating application
docs/app/          deployment, auth, Docker, testing
archive/           finished one-offs, kept for provenance
```

## What the study found, in four lines

- **89.0%** of Qwen3-14B-AWQ summaries were rated acceptable by expert
  librarians (AC1 0.757), with failures concentrated in non-scholarly sources
  (22% vs 4%) and taking the form of *inflated* apparent rigour.
- Across **12,007 machine ratings**, five models, three families and four
  prompt framings, **no LLM judge beat a one-line heuristic on source genre**
  (AC1 0.470). Machine quality judgement does not substitute for a human rater.
- The same models detect **100%** of seeded fabrication and identified **1,307
  unsupported claims** across 321 summaries. They are integrity screens, not
  quality gates.
- **Validate the input, not just the output.** Eleven summaries were generated
  from unreadable bytes; the summary-level audit scored nine of them 5.0, and a
  five-line deterministic check catches all eleven.

## How to contribute

**Suggest an article** -- open an issue with the *Suggest an article* template.
It creates a held Zotero item for triage.

**Comment on the draft** -- every comment is pulled, classified and
dispositioned by `pipeline/5_review/`, with the reasoning recorded rather than
applied silently. Substantive contributions earn authorship; see the review's
own *How we included people* paragraph.

**Rate summaries** -- the rating application serves summaries to logged-in
raters. 154 reviews from 14 raters underpin the study.

## Quick start (the rating application)

```bash
docker-compose up -d        # http://localhost:8787
# or, locally:
cd site && npm install && npm start
```

Full detail in [`docs/app/`](docs/app/).

## Project Goals

The project is designed to:

- synthesize a dispersed, interdisciplinary literature into a field-level
  account of GBLS;
- distinguish empirical evidence from practitioner experience, theoretical
  argument, and historical precedent;
- identify areas of agreement, disagreement, and uncertainty;
- document recurring service models, implementation conditions, and evidence
  gaps;
- support a literature review manuscript and related national needs-assessment
  research; and
- make the review process inspectable, repeatable, and maintainable as new
  sources are added.

The intended product is not an article-by-article annotated bibliography.
Sources are synthesized around library purposes, service models, design
conditions, outcomes, tensions, and research needs.

## Evidence Standards

The review gives greatest weight to empirical studies, experiments, surveys,
interviews, observations, systematic reviews, and meta-analyses. Local case
studies and practitioner reports are important for implementation knowledge
but are not treated as equivalent evidence of general outcomes. Historical
sources establish origins and continuity rather than contemporary
effectiveness.

Recurring claims are not automatically strong claims. The workflow explicitly
tracks:

- evidence type and methodology;
- library and audience context;
- null and mixed findings;
- adjacent evidence not conducted in libraries;
- practitioner recommendations with limited evaluation;
- baseline claims that require support; and
- unresolved or ambiguous bibliographic records.

## Provenance and honesty conventions

Every article record carries `generator`, `auditedBy` and `publishedAt`. The
113 human-rated summaries are **never rewritten** -- their text is the stimulus
those ratings describe, and changing it would orphan every finding in `study/`.
Where an automated pass could not verify something, the output says so rather
than asserting a result: `results/source_text_gate.csv` and
`results/full_corpus_audit.csv` both carry per-article reasons.

## Citation And License

A formal project citation and repository license have not yet been specified.
Until they are added, contact the project team before redistributing the corpus
or reusing substantial project materials. Copyright in the reviewed
publications remains with their respective rights holders; the summaries are
research notes and do not replace the original works.
