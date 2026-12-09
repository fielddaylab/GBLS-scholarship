# Can the summaries be trusted, and can the synthesis built on them be?

Two questions, written 2026-12-09 after the audit run returned a clean negative
result. They have different answers, and the second one is the one that
actually matters.

---

## Part 1 — Can Qwen3's summaries be trusted?

**Yes, with a known and bounded exception. The honest statement is:**

> 89% of **Qwen3-14B-AWQ** summaries clear the acceptability bar librarians
> agree on, and the failures are concentrated in one predictable place:
> non-scholarly sources, where the pipeline imposes a research-paper frame on
> documents that have none.

**The generator must be named in the claim.** All 113 rated articles were
summarised by `Qwen3-14B-AWQ`, verified from `Coded_By` provenance.
`qwen4-35b-a3b-w4a16` was first used 2026-12-08, after collection closed, and
**zero of its summaries have a human rating.** A claim phrased as "machine
summaries are acceptable" silently generalises across generators and is not
supported.

That is not a hedge; it is the strongest claim the evidence supports, and it is
reportable today. Three independent lines back it:

| evidence | result |
| --- | --- |
| 154 human reviews, 14 raters | mean 4.44 / 5; 89% rated acceptable; zero "unusable" |
| rater agreement on acceptability | AC1 = 0.757, substantial |
| posterior probability true rate > 80% | 0.998 |

**And the failure mode is identified, not mysterious.** Human rejection is
predicted by source genre, not by anything about the summary text:

| source genre | human mean | rejection rate |
| --- | --- | --- |
| scholarly (journal article, conference paper, book, thesis) | **4.60** | **4%** |
| everything else (toolkits, link lists, news, trade press) | **4.18** | **22%** |

Difference +0.41, p = 0.0018. **Non-scholarly sources are rejected 5.1× more
often.** The reviewer comments say exactly why, repeatedly and independently:
*"creating a grandiose version of this paper — the paper is a two page resource
link list"*, *"the source is a news report, but the summary leads the reader to
assign a higher degree of epistemic value"*, *"this summary creates a lot of
dialog for a document that is mostly links"*.

### So: how do you determine trustworthiness going forward?

**Not with an AI rater.** That was the plan and it failed, measurably:

| test | result |
| --- | --- |
| DeepSeek rating vs human score, 154 summaries | **r = −0.011** |
| AI score on human-rejected vs human-accepted | 4.15 vs 4.04, p = 0.49 |
| DeepSeek AC1 vs human | 0.685 — **vs 0.677 for a weighted coin** |
| stricter "peer reviewer" prompt | r = +0.011, no better |

A frontier open-weights auditor, self-consistent at AC1 = 0.978 and catching
100% of seeded corruptions, **cannot distinguish the summaries humans rejected
from the ones they accepted.** It reads the imposed Purpose/Methods/Findings
scaffold as good structure and rewards it — it is blind to the one defect that
matters here, because that defect is a mismatch between summary form and source
genre rather than an internal flaw.

**What does work, and is cheap:**

1. **A genre screen.** Classify the source type, then route. AI genre
   classification was accurate in spot checks (4 of 6 human-rejected articles
   correctly identified as `resource_list_or_link_guide`), and genre alone
   reaches AC1 = 0.470 against human acceptability — on the same order as the
   frontier model's own rating (0.632), for a fraction of the cost. **The
   source's genre is a better predictor of summary quality than the summary's
   content.**
2. **Fix the generator rather than the gate.** Make the
   Purpose/Methods/Findings scaffold conditional on source type. This removes
   the defect instead of detecting it, and it is the single highest-value change
   available — it addresses the +0.41 genre gap and the fabrication penalty
   (fabrication 3.41 vs omission 4.22, p = 0.017) in one edit.
3. **Use the AI auditor for what it demonstrably does.** 100% detection of
   seeded corruptions, zero false negatives across 240 control ratings. That is
   a real integrity screen for truncated inputs, entity errors, fabricated
   numbers and wrong-article substitutions at corpus scale. It is not a quality
   gate.
4. **Keep humans on a stratified sample.** Because the failures are
   concentrated, you do not need to review everything. Oversample
   non-scholarly sources — 22% rejection there against 4% for scholarly means
   human attention is ~5× more productive per review when aimed at the
   non-scholarly tail.

---

## Part 2 — Can the synthesis built from them be trusted?

**This is the harder and more important question, and nothing measured so far
addresses it.** Every result above is about whether a summary faithfully
represents *one* source. A literature review makes a different kind of claim:
that a body of work collectively supports some statement.

Summary-level accuracy does not transfer. A review can be built entirely from
accurate summaries and still be wrong, in at least five ways none of the current
instruments can see:

| failure | what it looks like | why summary accuracy cannot catch it |
| --- | --- | --- |
| **unsupported generalisation** | "studies consistently show X" from three studies, one of which found X | each summary is faithful; the aggregation is not |
| **citation-claim drift** | a sentence cites four articles; two actually support it | the sentence is new text, not in any summary |
| **selection bias** | the outline's sections are populated only by articles that fit them | every cited summary is accurate; the absences are invisible |
| **genre laundering** | a blog post's claim, summarised formally, cited as evidence alongside an RCT | exactly the defect the auditor rewards (see Part 1) |
| **lost hedging** | source says "may suggest in some contexts"; review says "demonstrates" | the hedge survives the summary and dies in the synthesis |

The last two matter most here, because the corpus is 39% non-scholarly and the
auditor has been shown to *reward* genre inflation.

### How to determine whether the synthesis is accurate and useful

These are separate properties and need separate tests.

#### Accuracy: claim-level traceability, not document-level review

The unit of verification has to be **the individual claim**, not the review and
not the summary. Concretely:

1. **Every assertion carries its citations** in the draft, and the pipeline can
   resolve each citation to a specific summary and through it to a source span.
   This is a tooling requirement, not an analysis one, and it has to exist
   before any verification is possible.
2. **Claim-support audit.** For each cited claim, check: does the cited summary
   actually support this? Does the *source* support it? This decomposes the hard
   question into many easy ones. The one probe I ran suggests raw
   "count unsupported claims" does **not** work (human-rejected summaries
   averaged 7.5 flagged claims, human-rated-5 averaged 8.5 — it measures density,
   not error), so the question must be asked per claim against a specific cited
   sentence, not as a global count.
3. **Hedge preservation.** For each claim, compare the modal strength of the
   source, the summary and the review sentence. Strength that increases along
   that chain is the specific, detectable form of the inflation problem.
4. **Evidence-tier labelling.** Every citation carries its source genre, so a
   claim resting on three link guides is visibly different from one resting on
   three empirical studies. This is where the Part 1 genre classifier pays off
   twice.
5. **Negative controls at the synthesis level.** The technique that worked for
   summaries works here: plant claims that are *not* supported by their
   citations, and measure whether the audit catches them. Without seeded errors
   you cannot distinguish a careful audit from a credulous one — which is
   precisely how the summary-level auditor fooled an agreement statistic.

#### Usefulness: only humans can judge this, and it is a different rubric

"Useful" is not "accurate". A review can be fully accurate and useless — a
faithful list of 200 findings with no argument. Usefulness is a judgement about
whether the synthesis **answers the question the outline poses**, and that is
not available to an auditor that has not read the field.

What makes this tractable is that **you wrote the outline**. That gives a
testable standard the summaries never had:

- **Section-level sufficiency.** For each outline section, does the cited
  evidence actually address the section's claim, or merely sit near its topic?
  You can answer this per section; a model cannot.
- **Coverage audit, the reverse direction.** Which corpus articles were *not*
  cited anywhere, and is that defensible? This is the only check that can find
  selection bias, and it requires the exhaustive corpus — which is the real
  argument for completing the 2,305-article pass.
- **Someone else's outline.** The sharpest test of a synthesis is whether a
  second researcher, given the same corpus and a different outline, reaches
  compatible conclusions. Expensive, but it is the only real check on
  outline-driven confirmation.

---

## Recommended sequence

| # | action | cost | what it settles |
| --- | --- | --- | --- |
| 1 | Make the summary scaffold conditional on source type | one prompt change | removes the dominant defect rather than detecting it |
| 2 | Genre-classify and label every source | cheap, automated | enables evidence tiering and stratified review |
| 3 | Run the AI auditor as an integrity screen only | ~$2 at corpus scale | catches truncation, entity and number errors |
| 4 | Stratified human review, oversampling non-scholarly | ~2 h per rater | bounded trust claim for the summary layer |
| 5 | Build claim→citation→summary→source traceability | engineering | **precondition for any synthesis verification** |
| 6 | Seed unsupported claims into a draft section and audit | small | shows whether the synthesis audit detects anything |
| 7 | Section-level sufficiency and coverage review, by you | your time | the only usefulness evidence that exists |

Steps 1–4 are refinements of work already done. **Steps 5–7 are a new and
larger project**, and the honest position is that the synthesis layer currently
has *no* validity evidence at all — not weak evidence, none. The present data
says nothing about it either way.

## The one-paragraph version

The summaries can be trusted at the level the evidence supports: 89% acceptable
to librarians, with failures concentrated in non-scholarly sources and caused by
a known, fixable prompt defect. Determining that did not require an AI rater and
cannot use one — a frontier auditor scores human-rejected and human-accepted
summaries identically (r = −0.011), because it rewards the exact scaffold
inflation that humans penalise. The synthesis built on those summaries is a
separate claim with separate failure modes, none of which summary-level accuracy
can detect, and it needs claim-level traceability plus seeded unsupported claims
before anything can be said about it. Accuracy there is auditable; usefulness is
yours to judge, and the outline you wrote is what makes it judgeable.
