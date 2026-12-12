# J1 local pre-pass — advisory machine verdicts

Model: `class:chat.local.advanced` → **qwen4-35b-a3b-w4a16**, provider `local`
(verified by the `X-Fleet-Provider` response header, 2026-12-12).

**80 J1 items attempted, 71 usable, 9 failed.**
Failures are reply-parsing failures (8 produced no JSON
object, 1 produced malformed JSON), not refusals.

| advisory answer | count |
| --- | --- |
| `supported` true | 48 / 71 |
| `overstates` true | 37 / 71 |

Blind strength classification: {'descriptive': 30, 'argued': 26, 'measured': 14, 'anecdotal': 1}

**Blind strength vs the pipeline's own label: 57/71 = 80% agreement.**

## The first version of this pre-pass was broken, and the data showed it

v1 asked *"the claim is labelled as {strength} evidence — does the label
match?"* and got **true on 73 of 73 usable items**. A question with no variance
carries no information and cannot be reported as agreement. The cause was the
prompt, not the model: the label was stated as established fact and the model
was asked to confirm it, which is a leading question.

v2 withholds the label and asks the model to classify the evidence blind, which
is what the human instrument does, so the two remain comparable. The answer now
varies across all four categories. The v1 run is kept at
`j1_prepass_local.v1-leading-question.jsonl` as the record of the defect.

A parser bug was fixed in the same pass: `message.content` is `None` on these
lanes when the model puts its output in `reasoning_content`, which silently
failed 5 of 80 items with a `TypeError`.

## Where the model and the pipeline disagree on evidence strength

| pipeline label → model verdict | n |
| --- | --- |
| argued → argued ✓ | 25 |
| descriptive → descriptive ✓ | 23 |
| measured → measured ✓ | 8 |
| descriptive → measured | 5 |
| anecdotal → descriptive | 5 |
| argued → descriptive | 2 |
| descriptive → argued | 1 |
| anecdotal → anecdotal ✓ | 1 |
| argued → measured | 1 |

These disagreements are the most useful output here. The human J2 instrument
asks the same question, so where a reviewer sides with the model against the
pipeline's label, the label is wrong and the claim's reported evidence strength
needs correcting in the review.

## These verdicts are never shown to a reviewer before they answer

They exist so the project can report model-vs-human agreement on J1
specifically. J1 is a verification task — is this claim in this text — which is
the shape the models handled well in the reliability study (100% of seeded
fabrication detected). It is not the shape they failed at: acceptability
judgement, where no model beat a one-line genre heuristic across 12,007
ratings.

**9 of 80 items have no machine verdict.** They stay in the
human queue regardless; the pre-pass is advisory, so a missing advisory verdict
costs nothing.
