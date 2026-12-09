# Intake policy: what gets summarised

**Effective 2026-12-09.** Applies to every summarisation run from this date
forward, including the exhaustive expansion.

## The rule

**No document is summarised until its extracted text passes
`analysis/15_check_source_texts.py`.** A source that fails the gate is
quarantined and re-extracted or dropped. It is never handed to a model.

```sh
python3 analysis/15_check_source_texts.py              # report
python3 analysis/15_check_source_texts.py --quarantine # move failures aside
```

## Why this exists

The integrity screen on the newly published articles found summaries built on
**raw PDF bytes**. `6AY5Q2NZ` was 2.3 MB beginning `%PDF-1.7`; `Q5AX7AWD` was
31 MB of the same. Text extraction had failed silently, the generator received
a binary stream, and it produced fluent, detailed summaries asserting specific
market figures and enrollment numbers that exist nowhere in the input.

Sweeping the whole corpus found **13 of 336 published articles (3.9%)** in that
state, plus 3 of 336 extracted `.txt` files that are encoded rather than prose.

**The decisive fact: the AI summary audit missed 10 of the 13.** It scored nine
of them **5.0** and a tenth 4.0. That is not a failure of the auditor — it is
structural. The *summary* reads well, and a summary-level judge grades the
summary. Invention from no input produces clean prose.

So this defect is:

- **undetectable downstream** — the output looks correct
- **trivially detectable upstream** — the input starts with `%PDF`
- **free to check** — no model call, pure string inspection

That asymmetry is the whole argument. Validate the input, not just the output.

## Criteria

A source text fails if any of these hold:

| check | threshold | why |
| --- | --- | --- |
| PDF magic bytes | text begins `%PDF` | extraction failed; this is the container, not the document |
| PDF object markers | ≥3 of `/Type`, `/Pages`, `/Catalog`, `/Font`, `/XObject`, `/Linearized` plus `obj` | raw container leaked through |
| non-text ratio | >8% non-printable or `\ufffd` | binary or mis-decoded |
| space ratio | <8% spaces in texts over 2,000 chars | encoded, not prose |
| length | <500 characters | nothing to summarise; a model asked to summarise nothing invents something |

Checks run cheapest-first and report every reason, not just the first, so a
re-extraction attempt knows what it is fixing.

## Scope of the check

It inspects **extracted text only** — `0_human_sources/source_texts/*.txt` and
the `sourceText` field of published article JSON. The original `.pdf` files in
the same directory are supposed to be binary.

*(An earlier version globbed the whole directory and flagged all 227 original
PDFs as failures. 230 reported failures were really 3, and the noise buried
them. When a gate reports an implausible failure rate, suspect the gate.)*

## Where it sits in the pipeline

```
 harvest -> extract text -> [ INTAKE GATE ] -> generate -> integrity screen -> publish
                                   |
                                   +-> quarantine: re-extract or drop
```

The gate is **before** generation, which is the point. The integrity screen
after generation stays — it catches a different class of defect (truncation,
entity errors, fabricated numbers, wrong-article substitution) — but it cannot
substitute for the gate, as the 10 missed cases demonstrate.

## Outstanding remediation

The 13 affected articles are already published. None has a human rating, so no
existing finding is affected, but they should be re-extracted or withdrawn
before anyone rates them:

```
6AY5Q2NZ  6PDP6XKA  A3MMB7BI  CQK5X98J  EWFRJ3U8  M4BHEU53  NV656ZFJ
NXAMPNBZ  PQUI4EBZ  Q5AX7AWD  XNUZD28J  ZIM2KBT6  ZTU5FAVS
```

Full detail with per-article reasons in `results/source_text_gate.csv`.
