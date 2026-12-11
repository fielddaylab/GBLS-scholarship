#!/usr/bin/env python3
"""Report which model generated each arm of the study, and flag self-preference.

A model appears here in two unrelated roles: GENERATOR (wrote the summary) and
AUDITOR (rates it).  Conflating them invalidates the result, because LLM judges
are documented to prefer their own family's output -- an auditor scoring its own
lineage inflates agreement for reasons unrelated to quality.

The generators are historical and fixed.  This script recovers them from the
Coded_By provenance field and from git, so the mapping is verifiable rather than
remembered, and prints which auditors are disjoint from which arm.

    python3 11_model_provenance.py
    python3 11_model_provenance.py --auditor Qwen3-14B-AWQ

Writes results/model_provenance.csv.
"""

from __future__ import annotations

import argparse
import collections
import csv
import glob
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..", "..", "..")
CODED = os.path.join(REPO, "living-lit-review", "sources", "coded")
RESULTS = os.path.join(REPO, "human-in-the-loop-study", "output", "results")

ZOTERO_KEY = re.compile(r"\(([A-Z0-9]{8})\)")

# Family is what matters for self-preference, not the exact checkpoint.
# Swift-1.5-27B is Qwen-derived despite the name: its config.json reports
# architectures ["Qwen3_5ForConditionalGeneration"], model_type "qwen3_5".
# Family is decided by architecture, never by the marketing name.
FAMILY_PATTERNS = [
    ("qwen", "Qwen"),
    ("swift", "Qwen"),
    ("claude", "Anthropic"),
    ("opus", "Anthropic"),
    ("sonnet", "Anthropic"),
    ("haiku", "Anthropic"),
    ("gpt", "OpenAI"),
    ("o1", "OpenAI"),
    ("o3", "OpenAI"),
    ("llama", "Meta"),
    ("mistral", "Mistral"),
    ("mixtral", "Mistral"),
    ("gemma", "Google"),
    ("gemini", "Google"),
    ("deepseek", "DeepSeek"),
    ("glm", "Zhipu"),
    # Fleet paid-relay model names, so the checker recognises them.
    ("fable", "Anthropic"),
    ("luna", "OpenAI"),
    ("terra", "OpenAI"),
    ("astra", "OpenAI"),
]


# Whether the weights are obtainable, which is what matters for a living
# review: the instrument must stay runnable and third-party reproducible after
# any single vendor's API goes away.  Verified 2026-12-08.
OPEN_WEIGHTS = {
    "deepseek": "MIT (deepseek-ai/DeepSeek-V4.1-Flash-1017)",
    "glm": "MIT (zai-org/GLM-5.3)",
    "qwen3": "Apache 2.0",
    "qwen4-35b": "open",
    "swift": "open (Qwen-derived)",
    "llama": "Llama community licence",
    "mistral": "Apache 2.0",
    "gemma": "Gemma terms",
}

CLOSED_WEIGHTS = ("claude", "opus", "sonnet", "haiku", "fable", "gpt", "luna",
                  "terra", "astra", "gemini", "qwen4-max")


def weights_status(model_string):
    """'open', 'closed' or 'unknown' for a model name."""
    if not model_string:
        return "unknown"
    lowered = model_string.lower()
    for needle in CLOSED_WEIGHTS:
        if needle in lowered:
            return "closed"
    for needle, _ in OPEN_WEIGHTS.items():
        if needle in lowered:
            return "open"
    return "unknown"


def family_of(model_string):
    """Map a model string to its family, or None if unrecognised."""
    if not model_string:
        return None
    lowered = model_string.lower()
    found = []
    for needle, family in FAMILY_PATTERNS:
        if needle in lowered and family not in found:
            found.append(family)
    return found or None


def git(*args):
    result = subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True)
    return result.stdout if result.returncode == 0 else ""


def coded_by_index():
    """zotero key -> Coded_By string, from the coded corpus markdown."""
    index = {}
    for path in glob.glob(os.path.join(CODED, "*.md")):
        match = ZOTERO_KEY.search(os.path.basename(path))
        if not match:
            continue
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        field = re.search(r"Coded_By:\s*(.+)", text)
        index[match.group(1)] = field.group(1).strip() if field else None
    return index


def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--auditor",
        action="append",
        default=[],
        help="auditor model name; repeatable. Checks it against each arm.",
    )
    args = parser.parse_args()

    provenance = coded_by_index()
    rows = []

    # ---------------------------------------------------------------- arms
    reviews = read_csv(os.path.join(REPO, "human-in-the-loop-study", "data", "clean", "summary_reviews.csv"))
    rated = {
        r["article_id"]
        for r in reviews
        if r["is_ai"] == "0" and r["exclude_primary"] == "0"
    }

    controls = read_csv(
        os.path.join(REPO, "human-in-the-loop-study", "data", "raw", "negative_controls", "manifest.csv")
    )
    pairs = read_csv(
        os.path.join(REPO, "human-in-the-loop-study", "data", "raw", "paired_summaries", "manifest.csv")
    )

    print("=" * 78)
    print("GENERATOR PROVENANCE BY ARM")
    print("=" * 78)
    print(
        "\nThese are historical and fixed.  Nothing here is a setting you choose;\n"
        "re-running a generator would produce different text and orphan the\n"
        "human ratings attached to the current text."
    )

    arms = []

    if rated:
        counts = collections.Counter(provenance.get(a, "UNKNOWN") for a in rated)
        arms.append(("clean (humans rated)", len(rated), counts))

    if controls:
        counts = collections.Counter(
            provenance.get(r["source_article"], "UNKNOWN") for r in controls
        )
        arms.append(("negative controls", len(controls), counts))

    if pairs:
        # weak side = pre-audit text; read it from git for a sample
        weak_counts = collections.Counter()
        for row in pairs[:20]:
            text = git("show", f"{row['audit_commit']}^:{row['source_file']}")
            field = re.search(r"Coded_By:\s*(.+)", text)
            weak_counts[field.group(1).strip() if field else "UNKNOWN"] += 1
        arms.append((f"paired, weak side (sampled 20 of {len(pairs)})", len(pairs), weak_counts))
        arms.append(
            (
                "paired, strong side",
                len(pairs),
                collections.Counter({"claude-opus-5 (revision)": len(pairs)}),
            )
        )

    for name, n, counts in arms:
        print(f"\n{name}  (n={n})")
        for model, count in counts.most_common():
            fams = family_of(model)
            label = "/".join(fams) if fams else "unrecognised family"
            print(f"   {str(model)[:56]:56s} {count:4d}   [{label}]")
            rows.append(
                {
                    "arm": name,
                    "n": n,
                    "generator": model,
                    "family": "/".join(fams) if fams else "",
                    "count": count,
                }
            )

    if rated and pairs:
        overlap = rated & {p["article_id"] for p in pairs}
        print(f"\noverlap between the rated set and the pair set: {len(overlap)}")
        if not overlap:
            print("   none -- no article appears in both arms, so the arms are independent")

    # --------------------------------------------------- provenance assertion
    # This has been got wrong repeatedly in drafts: the summaries librarians
    # rated were written by Qwen3-14B-AWQ, and qwen4-35b was not used until
    # 2026-12-08, AFTER collection closed.  Assert it rather than trusting
    # anyone to remember.
    print("\n" + "=" * 78)
    print("WHICH GENERATORS HAVE HUMAN RATINGS?")
    print("=" * 78)
    rated_generators = collections.Counter(
        provenance.get(a, "UNKNOWN") for a in rated
    )
    all_generators = collections.Counter(provenance.values())
    print(f"\n{'generator':52s} {'in corpus':>10s} {'rated':>7s}")
    for model, total in all_generators.most_common():
        if not model or model.startswith("["):
            continue
        print(f"{str(model)[:52]:52s} {total:10d} {rated_generators.get(model, 0):7d}")
        rows.append(
            {
                "arm": "generator_rating_coverage",
                "n": total,
                "generator": model,
                "family": "/".join(family_of(model) or []),
                "count": rated_generators.get(model, 0),
            }
        )

    unrated = [
        m
        for m, total in all_generators.items()
        if m and not m.startswith("[") and rated_generators.get(m, 0) == 0
    ]
    if unrated:
        print(
            "\n   *** GENERATORS WITH ZERO HUMAN RATINGS ***\n"
            "   No human-derived finding transfers to these models. A trust\n"
            "   claim about their output needs its own human ratings.\n"
        )
        for model in unrated:
            print(f"      {model}")
    if len(rated_generators) == 1:
        only = next(iter(rated_generators))
        print(
            f"\n   Every rated summary was written by {only}.\n"
            f"   State the generator in any published claim; "
            f'"machine summaries are\n   acceptable" generalises beyond the evidence.'
        )

    # ------------------------------------------------- auditor disjointness
    print("\n" + "=" * 78)
    print("AUDITOR vs GENERATOR: self-preference check")
    print("=" * 78)

    arm_families = {}
    for name, _, counts in arms:
        fams = set()
        for model in counts:
            for family in family_of(model) or []:
                fams.add(family)
        arm_families[name] = fams

    # Defaults are the auditors actually reachable on the fleet gateway,
    # verified 2026-12-08.  Note there is no model named "sol": the
    # OpenAI-family models on the paid relay are Luna, Terra and Astra.
    auditors = args.auditor or [
        "Qwen3-14B-AWQ",
        "qwen4-35b-a3b-w4a16",
        "claude-fable-5-1",
        "claude-opus-5",
        "claude-sonnet-5-5",
        "gpt-6-luna",
        "deepseek-v4.1-flash-1017",
        "glm-5.3",
    ]

    print(
        "\n'same family' does not mean unusable -- it means the result measures\n"
        "self-preference and belongs in the control condition, not the headline.\n"
    )
    header = (
        f"{'auditor':26s}{'weights':>9s}"
        + "".join(f"{n.split(' (')[0][:14]:>16s}" for n in arm_families)
    )
    print(header)
    for auditor in auditors:
        fams = set(family_of(auditor) or [])
        status = weights_status(auditor)
        cells = []
        for name, gen_fams in arm_families.items():
            if not fams:
                cells.append("unknown")
            elif fams & gen_fams:
                cells.append("SAME FAMILY")
            else:
                cells.append("disjoint ok")
        print(
            f"{auditor:26s}{status:>9s}"
            + "".join(f"{c:>16s}" for c in cells)
        )
        for name, cell in zip(arm_families, cells):
            rows.append(
                {
                    "arm": name,
                    "n": "",
                    "generator": f"auditor:{auditor}",
                    "family": "/".join(sorted(fams)),
                    "count": cell,
                }
            )

    print(
        """
Reading this table:

  * The CLEAN arm carries every human rating, so the headline claim ("an LLM
    auditor reproduces human acceptability verdicts") must come from an auditor
    that is disjoint from the clean arm's generator.
  * No single auditor is disjoint from all arms, which is why the design calls
    for 4-6 auditors across families, reported separately and never pooled.
  * Run the same-family auditors too: the self-preference delta they produce is
    the control that makes the primary auditors credible.
  * For a LIVING review, prefer open weights among the disjoint options: the
    instrument then stays runnable and third-party reproducible after any one
    vendor's API changes. Note that open weights is not the same as "fits on
    current hardware" -- see results/MODEL_ROLES.md for the VRAM arithmetic."""
    )

    os.makedirs(RESULTS, exist_ok=True)
    out = os.path.join(RESULTS, "model_provenance.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh, fieldnames=["arm", "n", "generator", "family", "count"]
        )
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nwrote {out} ({len(rows)} rows)")


if __name__ == "__main__":
    main()
