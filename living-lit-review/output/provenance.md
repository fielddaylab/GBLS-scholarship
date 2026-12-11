---
comments: false
---

# Provenance

Every sentence the pipeline added or revised in this version has a record
saying what changed, which article it came from, which model wrote it, and what
checked it. The records are in
[`provenance/sentences.csv`](https://github.com/fielddaylab/GBLS-scholarship/blob/main/living-lit-review/output/provenance/sentences.csv),
one row per sentence.

## What is recorded for v0.3

| | count |
| --- | --- |
| paragraphs the pipeline changed | **85** |
| sentences recorded | **538** |
| sentences added, carrying new evidence | **141** |
| sentences revised, same claim reworded | **190** |
| sentences unchanged within a changed paragraph | 207 |
| added sentences naming their source article | **141** |
| distinct source articles cited by new sentences | **122** |

Added and revised sentences in v0.3 were written by `claude-fable-5-1` from
claims extracted from newly summarised articles, and then checked by
deterministic verification before replacement: content preservation, padding,
attribution strength, and repeated openers. A rewrite that dropped or
re-attributed existing content was rejected rather than published, which is why
**13 proposed rewrites do not appear here** — they were never applied.

### Where the changes landed

| section | sentences added or revised |
| --- | --- |
| Instruction, Orientation, and Information Literacy | 48 |
| Games for Learning, Health and Well Being | 24 |
| Community, Belonging, Wellness, and the Public Commons | 20 |
| Escape Rooms and Breakout Games | 18 |
| Virtual Reality, Augmented Reality, and Immersive Technologies | 15 |
| Professional Practice, Education, and Training Gaps | 14 |
| Research, Scholarship, and Creative Production | 13 |
| Games, Gamification, and Play | 11 |
| Games as Cultural Media and Heritage | 11 |
| Review and Synthesis Approach | 10 |
| Ground Services in Purpose, Audience, and Institutional Contex | 10 |
| Games as Mainstream Cultural Media | 9 |
| Games as Participatory and Expressive Media | 9 |
| Evaluate, Adapt, and Decide What to Sustain | 9 |
| Game Evaluations are Not Without Concern | 8 |
| Challenges to Cataloging Games | 8 |
| Description, Discovery, and Games Advisory | 8 |
| Circulating and In-Library Game Collections | 8 |
| Game Modalities in Library Contexts | 7 |
| Facilitate Inclusive and Meaningful Participation | 7 |
| Tabletop Role-Playing and Live-Action Role-Playing Programs | 6 |
| Game Design Workshops, Jams, and Participatory Creation | 6 |
| Evidence Quality and Outcome Gaps | 6 |
| Clubs and Recurring Play Groups | 5 |
| Libraries, Public Knowledge, and the Contemporary Information  | 4 |
| Defining Games-Based Library Services | 4 |
| Existing Library Information Systems | 4 |
| Build Institutional Capacity and Sustainable Service Models | 4 |
| Infrastructure, Metadata, Licensing, and Preservation Gaps | 4 |
| Outreach, Participation, and New Audiences | 3 |
| Tournaments and Esports | 3 |
| Library Services Inside Games and Virtual Worlds | 3 |
| Equity, Accessibility, and Participation Gaps | 3 |
| Conclusion | 3 |
| Historical Continuities and the Evolving Library Mission | 2 |
| Comparative, Longitudinal, and Implementation Research | 2 |
| Cross-Cutting Conditions for Effective Games-Based Library Ser | 1 |
| National Survey and Needs-Assessment Agenda | 1 |

## Fields

| Field | Meaning |
| --- | --- |
| `sentence_id` | Stable ID within this record, for example `s00042`. |
| `version_added` | Version in which the sentence was added or revised. |
| `paragraph_id` | The manuscript paragraph it belongs to, as used by the integration pipeline. |
| `section` | Section heading it sits under. |
| `status` | `added` (new evidence), `revised` (same claim reworded), `moved`, or `unchanged`. |
| `source_keys` | Zotero keys of the articles whose claims produced the sentence. |
| `source_citation` | Full citation of the first such article. |
| `evidence_strength` | How the classifier rated that evidence: measured, descriptive, argued, or anecdotal. |
| `author` | Model or person that wrote it. |
| `audited_by` | What checked it before publication. |
| `rationale` | One line on why the paragraph changed. |
| `date` | Date recorded. |
| `sentence` | The sentence itself, so a reader can match a record to the text. |

## What this record does not cover

Four limits, stated because a provenance record that overstates its coverage is
worse than none:

1. **Hand edits by the authors are not in the CSV.** They are attributed to the
   authors through the git history, which shows who changed what and when. The
   reason for a hand edit cannot be recovered from the text afterwards, so it is
   not invented here.
2. **v0.1 and v0.2 predate this record.** They were a human-written draft and a
   snapshot of the public review draft, assembled before sentence-level
   provenance existed. Nothing is back-attributed to them.
3. **Sentences the pipeline left alone are not listed**, except where they sit
   inside a paragraph it rewrote. The review contains far more sentences than
   appear here.
4. **`status` is inferred from a sentence-level diff**, not from the model's own
   report. A sentence that gained a citation absent from the earlier version is
   recorded as `added`; one that changed wording while carrying the same claim is
   `revised`. The distinction is deliberate: calling a rewording "added" would
   overstate how much new evidence entered the review.

The record is rebuilt from the pipeline's own outputs by
`living-lit-review/pipeline/stages/9_verify/37_build_provenance.py`, so it is
regenerated on every run rather than maintained by hand.
