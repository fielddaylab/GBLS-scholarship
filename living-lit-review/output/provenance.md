---
comments: false
---

# Provenance

Every sentence added by the pipeline gets a record that says who or what wrote it and why.
The records are kept in `living-lit-review/output/provenance/sentences.csv`, one row per sentence.

| Field | Meaning |
|---|---|
| `sentence_id` | Stable ID, for example `s0412`. Does not change when text moves. |
| `version_added` | Tag where the sentence first appeared (`v0.3`). |
| `section` | Section heading it sits under. |
| `source_keys` | Zotero keys of the articles it cites. |
| `author` | `human:<name>` or the model name, for example `claude-opus-5`. |
| `audited_by` | Model or person who checked it, or blank. |
| `rationale` | One line: why this sentence was added. |
| `date` | Date added. |

Hand edits by the authors are recorded as `human:<name>`; the git history shows who and when.
Records are written at the moment a sentence is inserted, because the reason cannot be recovered afterwards.

Status: the sentence IDs and records start with the next version. v0.1 and v0.2 predate this record.
