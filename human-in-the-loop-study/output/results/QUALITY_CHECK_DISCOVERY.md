# A quality check the human review discovered

How 11 fabricated summaries were found, why the pipeline could not have caught
them, and what changed. Recorded 2026-12-09.

**The short version: the human review was not only the thing being validated —
it was the instrument that found the pipeline's worst defect.** Nothing
automated flagged it. The reviewers' free-text comments did.

---

## The chain of discovery

**1. Reviewers complained about something the scores did not capture.** Of 154
reviews, 60 carried a free-text comment, and the recurring theme was not
inaccuracy in the usual sense. It was genre inflation: *"creating a grandiose
version of this paper — the paper is a two page resource link list"*, *"the
source is a news report, but the summary leads the reader to assign a higher
degree of epistemic value"*. Six separate notes objected that a summary was
longer than its source.

**2. Those comments motivated a defect-specific audit.** Because the complaints
were about *invention* rather than *imprecision*, the round-3 audit was built
to ask a different question — not "is this good" but "does every claim appear
in the source". That pass removed **252 unsupported claims across 104
summaries**.

**3. Running it surfaced two summaries that could not be audited at all.** Their
source text began `%PDF-1.7` followed by binary. Text extraction had failed
silently; the generator had received the PDF container and written a fluent,
confident summary from it.

**4. A corpus sweep found 11 in that state** — 10 raw PDF binaries plus one at
12% non-text characters, out of 336 published articles (3.3%). None had a human
rating, so no published finding was affected.

**5. The decisive measurement: the AI summary audit had missed most of them.**
It scored nine of the eleven **5.0** and a tenth 4.0. That is not auditor
failure — it is structural. The *summary* reads well, and a summary-level judge
grades the summary. Invention from no input produces clean prose.

---

## Why no automated check caught it

| defence | why it failed |
| --- | --- |
| generator prompt | It **did** say "if it is empty, truncated, or garbled, stop and report the problem instead of inventing content." The model ignored it. |
| audit trigger | Fired only on low/medium confidence, category conflict, or a 10–20% sample. These summaries were **high-confidence and internally consistent**, so they matched nothing. |
| audit instruction | Said only "if it scores below 4/5, revise it so it does" — which on an invented summary means *polishing the invention*. No instruction to delete unsupported content existed anywhere in the prompt. |
| AI quality rating | Scored the fabrications 4.0–5.0. The prose was good. |

**226 of 227 Qwen3-14B summaries carry unfilled audit placeholders** —
`Audited: [yes | no]`. The audit stage was written in June and applied to three
articles before 2026-12-09.

---

## The replication, and why instructions are not enough

Given the same model (`qwen3-14b-awq`), the same round-2 prompt verbatim, and
the same binary input, the failure reproduces — but **not deterministically**:

| article | round-2 prompt | round-3 prompt |
| --- | --- | --- |
| 6AY5Q2NZ | **invented** | — |
| Q5AX7AWD | **invented** | **invented** |
| M4BHEU53 | refused | refused |
| XNUZD28J | refused | refused |
| ZIM2KBT6 | **invented** | **invented** |
| A3MMB7BI | **invented** | refused |

Round 2 invented on 4 of 6; round 3's explicit `UNREADABLE_SOURCE` rule reduced
that to 2 of 5. Better, not reliable.

**The mechanism explains the inconsistency.** PDF containers leak readable XMP
metadata — `<xmp:CreatorTool>Adobe InDesign 21.2`, `Title(routledgUS_17790)`,
`CreationDate(D:20080811...)`, `<pdfaSchema:schema>PRISM metadata`. `ZIM2KBT6`
yielded 26 prose-like ASCII runs; the model mined them, found an author and
year, and invented "Zambrano2026" plus a study around it. **Files with richer
embedded metadata produce more convincing fabrication.**

So whether the model refuses depends on how much readable junk the container
happens to leak — not on the instruction. **A prompt cannot be relied on to
prevent fabrication from noise.**

---

## What changed

**1. A deterministic intake gate** (`analysis/15_check_source_texts.py`), now
policy: no document is summarised until its extracted text passes. It never
asks a model anything — it checks whether the text begins `%PDF`. See
[`INTAKE_POLICY.md`](INTAKE_POLICY.md).

**2. The audit now runs on every article.** The uncertainty triggers are gone.

**3. The audit has a Step 0** that stops on unreadable source text, writes a
`REJECTED` provenance block, and explicitly forbids mining container metadata
to reconstruct an article.

**4. Audit Step 3 is subtractive and verification-first.** Delete unsupported
claims, downgrade over-strong attribution, remove genre-inappropriate sections
— *then* polish. The prompt now states that a shorter summary is the correct
outcome, and names the old "revise it so it scores 4/5" instruction as the
defect so it is not restored.

---

## Why this belongs in the paper

It is a concrete, measured finding about **where validation has to sit** in an
LLM document pipeline:

- The defect was **undetectable downstream.** A frontier auditor scored the
  fabrications 5.0 because the prose was genuinely good.
- It was **unreliably preventable by instruction.** Both prompt versions told
  the model to refuse; both were ignored on some inputs.
- It was **trivially detectable upstream.** Five lines of string inspection,
  zero model calls, 100% detection.

That asymmetry — undetectable after, unreliable to forbid, trivial to check
before — is the generalisable result. **Validate the input, not just the
output.**

And the route by which it was found matters as much as the finding. The defect
was not surfaced by any metric; it was surfaced by **asking expert reviewers to
write down what bothered them**, and then taking the content of those comments
seriously enough to build a different kind of check. The free-text field was
doing measurement work that the five-point scales could not.
