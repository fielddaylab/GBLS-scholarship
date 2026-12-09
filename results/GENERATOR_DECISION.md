# Generator choice: confirmed, with one correction

2026-12-09. David's instinct: *"running future summaries with Qwen3-14B-AWQ is
the obvious defensible choice unless we are going to get a new human review
round in place, even though better models can now be run."*

**Confirmed. That is the right call, and for the right reason.** One caveat
matters and is not about the model.

---

## Why it is right

The 154 human ratings describe `Qwen3-14B-AWQ` output and nothing else. Switch
generators and the evidence does not come with you:

| | Qwen3-14B-AWQ | qwen4-35b / anything newer |
| --- | --- | --- |
| human ratings | **154, from 14 raters** | **0** |
| acceptance rate | 89% | unknown |
| rater agreement | AC1 0.757 | n/a |
| known failure mode | genre inflation, located and quantified | unknown |
| defensible claim today | **yes** | **no** |

Using a better model would almost certainly produce better summaries — and
would leave you unable to say so. You would trade a measured claim for an
unmeasured improvement. For a corpus whose whole purpose is to support a
literature review that has to survive peer review, that is the wrong trade.

**The counter-intuitive part worth stating in the paper:** holding the
generator fixed at a deliberately modest model is a *methodological strength*,
not a limitation. "A 14B local model clears the acceptability bar 89% of the
time" is a stronger and more useful finding than the same claim about a
frontier model, because it establishes a floor rather than a ceiling. Anyone
replicating with a better model should do no worse.

## The conditions under which this holds

Three, all currently true:

1. **No new human review round.** The moment one is funded and scheduled, the
   calculus flips — see below.
2. **The claim is phrased with the generator named.** "89% of Qwen3-14B-AWQ
   summaries", never "89% of machine summaries". The latter silently
   generalises across generators and is not supported.
3. **New summaries stay separable.** Keep `generator` recorded per article (now
   written into the published JSON) so a later analysis can split by generator
   rather than pooling incomparable things.

---

## The correction: the claim is also conditional on corpus composition

This is the part the instinct does not cover, and it matters more than the
model choice.

Acceptance is strongly genre-dependent, and **the genre mix of the unrated
articles is inverted relative to the rated ones**:

| | scholarly | non-scholarly |
| --- | --- | --- |
| measured acceptance | **95.7%** (n=94) | **78.3%** (n=60) |
| the 113 rated articles | 64% | 36% |
| the 223 unrated published articles | **40%** | **60%** |

Reweighting the measured per-genre rates to the new mix:

| corpus mix | projected acceptance |
| --- | --- |
| rated mix (64/36) | 89.4% — matches the observed 89% |
| **new published mix (40/60)** | **85.3%** |
| exhaustive expansion, if more non-scholarly still | ~83.6% |

**Same generator, same quality, acceptance falls from 89% to ~85%** purely
because the corpus composition shifts. Nothing degraded; the mix changed.

Two consequences:

- **Do not quote 89% for the newly published articles.** The defensible
  statement is per-genre: 96% for scholarly sources, 78% for everything else.
  Per-genre rates transfer across corpus mixes; the pooled rate does not.
- **Expect the exhaustive expansion to look worse without being worse.** The
  2,305-article frontier is harvested reference abstracts, which skew further
  from peer-reviewed scholarship. A falling headline number there is a
  composition artefact, and reporting it as degradation would be wrong.

---

## When to switch generators

The calculus flips when any of these becomes true:

| trigger | why |
| --- | --- |
| a new human review round is scheduled | you can re-measure, so the newer model's output gets its own evidence |
| **a validated judge exists** | re-measurement becomes nearly free, and generator choice stops mattering |
| the genre-conditional scaffold ships | the dominant defect is removed, which changes what a generator is being asked to do and invalidates the old baseline anyway |

The middle one is the real unlock, and it is why the judge is the bottleneck
rather than the generator. Until then every generator swap costs ~70 human
ratings (about 2 h each from 7 raters) to say anything about.

## Practical settings for the next round

```sh
# generation -- the validated generator
class:text.summarize    # routes to the local lane; override to Qwen3-14B-AWQ

# before generating, always
python3 analysis/15_check_source_texts.py      # 11 of 336 published summaries
                                               # were invented from unreadable
                                               # PDF bytes; free to prevent

# after generating, integrity only
python3 analysis/09_ai_rate_summaries.py --model class:code.paid.deepseek \
    --items clean --reps 1 --workers 8        # catches truncation, fabricated
                                               # numbers, wrong-article; NOT a
                                               # quality judgement
```

Record `generator` and `auditedBy` on every new article. The reason a paired
weak/strong arm could be reconstructed from git history at all is that
provenance was recorded; keep that habit.

## One thing not to do

Do not regenerate the 113 rated summaries with any model. Their text is tied to
154 human ratings. Rewriting it orphans every finding in this directory, and it
is the only unrecoverable action available in this pipeline.
