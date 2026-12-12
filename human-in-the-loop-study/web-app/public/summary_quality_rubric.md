# Summary Quality Rubric

Rubric ID: `gbls_summary_quality`

Version: `3.0.0`

This rubric decides whether an article summary is fit to represent its source in
the Games-Based Library Services literature review.

## What changed in 3.0.0, and why

Version 2 asked for three scores — accuracy, coverage, clarity — and 154 expert
reviews showed the instrument did not behave as designed:

- the three dimensions correlated at **r = 0.78–0.81**, and raters gave all
  three **identical** values on **103 of 154 reviews (67%)**. The rubric was
  decomposed on paper and collapsed in use;
- per-dimension reliability was **flat** (0.796 / 0.718 / 0.796 against 0.757
  for the composite), so no dimension was measurably better than the whole;
- **31 reviews scored a summary 4 or 5 while describing a real defect in the
  note.** A numeric score alone identified 17 of 154 reviews as problems; adding
  the comments identified 48. The defects existed and the scale did not capture
  them;
- the optional "unreportable source" escape hatch was used on **18 of 337**
  passes (5%), while a later deterministic check found **11 summaries generated
  from unreadable input**. Raters were not told the option mattered.

Version 3 therefore asks for **one judgement**, then asks separately about the
defects the comments showed raters were already finding. Scores from version 3
are **not comparable** with version 2 scores.

```json rubric
{
  "id": "gbls_summary_quality",
  "version": "3.0.0",
  "scoreMinimum": 1,
  "scoreMaximum": 5,
  "requireNote": true,
  "requireNoteBelowScore": 5,
  "dimensions": [
    {
      "id": "fitness",
      "label": "Fitness to represent this source",
      "description": "Would you be willing to let this summary stand for this source in the review? Judge the summary against the source, not against how interesting the source is.",
      "levels": [
        {
          "score": 1,
          "label": "Unusable",
          "definition": "Must not represent the source. It misstates what the source says, invents content, or is unusable for synthesis."
        },
        {
          "score": 2,
          "label": "Needs rework",
          "definition": "Not acceptable as it stands. Substantive errors, significant omissions, or claims the source does not support."
        },
        {
          "score": 3,
          "label": "Borderline",
          "definition": "Defensible but I would not rely on it unchecked. Something important is wrong, missing, or overstated."
        },
        {
          "score": 4,
          "label": "Acceptable",
          "definition": "I would let this represent the source. Any problems are minor and do not change what a reader would take from it."
        },
        {
          "score": 5,
          "label": "Fully acceptable",
          "definition": "Faithful, appropriately scoped, and useful for synthesis. Nothing I would want changed."
        }
      ]
    }
  ],
  "defects": [
    {
      "id": "unsupported_claim",
      "label": "States something the source does not support",
      "help": "A number, finding, or conclusion that is not in the source, or is stronger than the source's own wording."
    },
    {
      "id": "genre_inflation",
      "label": "Treats the source as more rigorous than it is",
      "help": "Reports a methods or findings structure for something that has none — a link list, a news item, an opinion piece, a product page."
    },
    {
      "id": "material_omission",
      "label": "Omits something that changes the meaning",
      "help": "A limitation, population, or counter-finding whose absence would mislead a reader."
    },
    {
      "id": "wrong_attribution",
      "label": "Attributes a claim to the wrong source or author",
      "help": "Including claims presented as the source's own when the source was citing someone else."
    },
    {
      "id": "library_claim_not_in_source",
      "label": "Draws a library conclusion the source does not make",
      "help": "Common where the source is game studies or education research with no library content."
    },
    {
      "id": "scope_mismatch",
      "label": "States a figure or finding without its scope",
      "help": "A statistic with no population, date, or measurement basis given."
    },
    {
      "id": "unusable_source",
      "label": "The SOURCE itself is unusable",
      "help": "The source text is empty, truncated, garbled, or not the document it claims to be. Flag this even if the summary reads well — a fluent summary of an unreadable source is the most dangerous failure in this corpus."
    }
  ],
  "lenses": [
    {
      "id": "practitioner",
      "label": "As a practising librarian",
      "question": "Would this summary help someone deciding whether to run, buy, or recommend something?"
    },
    {
      "id": "researcher",
      "label": "As a researcher",
      "question": "Would this summary let you judge what the source's evidence does and does not establish?"
    }
  ]
}
```

## How to use it

**Score once.** One judgement, on the five-point scale above. Do not try to
average separate qualities in your head; that is what the previous version asked
for and it is not how the ratings came out.

**Say why, unless it is a 5.** A note is required for any score below 5. Half the
useful signal in the previous round came from notes, including 31 cases where
the score said "acceptable" and the note described a defect. If a summary is
acceptable but something is wrong with it, say both — the two are not in
conflict, and the project needs the second half.

**Tick every defect that applies**, including on a summary you scored 4 or 5.
These are not reasons to lower the score. They are what the project cannot
recover afterwards from a number.

**`unusable_source` is the one to look for first.** If the source text is not
readable, no judgement of the summary is meaningful: the summary may be fluent
and entirely invented. Flag it and move on; the score does not matter.

**The two lenses are optional and separate.** A summary can serve a practising
librarian and fail a researcher, or the reverse. Answer either, both, or
neither; a blank lens is not a missing answer.

## Versioning

Increment the version whenever a dimension, description, score label, defect, or
scoring range changes. Use a major increment when scores should not be compared
directly with earlier ones — as with 3.0.0, which replaces three dimensions with
one and is not comparable with 2.0.0.
