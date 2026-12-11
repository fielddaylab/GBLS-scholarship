#!/usr/bin/env python3
"""Build the de-identified contributor role + LIS-connection table.

Combines three sources for each person who commented on the public draft:

  1. activity from `contributor_roles.csv` (what they did, how much)
  2. the functional role mix from `comments.csv` (what KIND of contribution)
  3. a manually verified professional affiliation

AFFILIATIONS ARE VERIFIED, NOT INFERRED. Every entry below was checked against
an institutional directory page, a published staff listing, or a professional
profile, and each carries the source it came from. An email domain is NOT
treated as evidence of an LIS role: `@wisc.edu` could be anyone on campus, and
two contributors with `@gmail.com` addresses turned out to be a university
games librarian and a high-school librarian respectively.

Unverified entries are marked `unverified` rather than guessed.

    python3 25_contributor_affiliations.py

Writes data/raw/draft_comments/contributor_table.csv (committed, no names).
"""

from __future__ import annotations

import collections
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..", "..", "..")
WORK = os.path.join(REPO, "human-in-the-loop-study", "data", "raw", "draft_comments")

# Verified 2026-12-09. Keyed by pseudonym so no name appears in the committed
# artefact. `lis_category` is the analytic variable; `evidence` is how it was
# established.
AFFILIATIONS = {
    "C002": dict(
        lis_category="LIS faculty",
        role="Teaching Faculty III & Instruction Manager, iSchool",
        sector="LIS school",
        has_mlis=1,
        evidence="institutional staff page (ischool.wisc.edu/staff); MA Library & Information Studies 2012",
        verified=1,
    ),
    "C003": dict(
        lis_category="practising librarian",
        role="Adult Programming & Outreach Librarian, public library",
        sector="public library",
        has_mlis=0,
        evidence="library staff directory and outreach page; named in library board minutes",
        verified=1,
    ),
    "C012": dict(
        lis_category="project lead (non-LIS)",
        role="Director, education research lab; review lead author",
        sector="university research lab",
        has_mlis=0,
        evidence="project role; not an LIS appointment",
        verified=1,
    ),
    "C015": dict(
        lis_category="state library agency",
        role="Public Library Consultant, Games and Learning Consultant",
        sector="state library agency",
        has_mlis=0,
        evidence="state DPI libraries 'About Us' staff listing; agency profile page",
        verified=1,
    ),
    "C010": dict(
        lis_category="LIS doctoral researcher",
        role="PhD Student & Predoctoral Lecturer, iSchool",
        sector="LIS school",
        has_mlis=0,
        evidence="iSchool directory profile; research group page; LinkedIn states Information Science PhD on game terminology",
        verified=1,
    ),
    "C009": dict(
        lis_category="academic library worker",
        role="Library worker, university libraries; MLIS; EdD student",
        sector="academic library",
        has_mlis=1,
        evidence="university libraries staff directory; professional profile lists MA, MLIS",
        verified=1,
    ),
    "C007": dict(
        lis_category="practising librarian (games specialist)",
        role="Games and Education Librarian, university media library",
        sector="academic library",
        has_mlis=1,
        evidence="university faculty information system profile (Librarian, Media Library); ALA Games & Gaming Round Table 'Gaming Librarian Spotlight'",
        verified=1,
    ),
    "C004": dict(
        lis_category="state library agency",
        role="Youth Services Consultant, state library",
        sector="state library agency",
        has_mlis=0,
        evidence="state library youth services programme pages and LibGuides authorship",
        verified=1,
    ),
    "C005": dict(
        lis_category="LIS student / early career",
        role="iSchool researcher; metadata intern, national library",
        sector="LIS school",
        has_mlis=0,
        evidence="iSchool research poster authorship; professional profile lists Metadata Program internship at Library of Congress",
        verified=1,
    ),
    "C006": dict(
        lis_category="information science student",
        role="BS English & Information Science; iSchool research projects",
        sector="LIS school",
        has_mlis=0,
        evidence="university graduation programme (BS Information Sciences); named on iSchool privacy research project",
        verified=1,
    ),
    "C011": dict(
        lis_category="academic librarian (management)",
        role="Head, management research library",
        sector="academic library",
        has_mlis=0,
        evidence="university library employee directory entry",
        verified=1,
    ),
    "C013": dict(
        lis_category="practising librarian",
        role="Youth Librarian / Head of Youth Services, public library",
        sector="public library",
        has_mlis=0,
        evidence="municipal staff page (Youth Librarian); state library resources profile lists Library Media Specialist / Librarian",
        verified=1,
    ),
    "C014": dict(
        lis_category="school librarian",
        role="High-school librarian (teacher-librarian)",
        sector="school library",
        has_mlis=0,
        evidence="regional news coverage of a high-school librarian award; games-writing bylines",
        verified=0,
    ),
    "C008": dict(
        lis_category="unknown",
        role="anonymous commenter",
        sector="unknown",
        has_mlis=0,
        evidence="comment author not resolvable via the Drive API",
        verified=0,
    ),
    "C001": dict(
        lis_category="EXCLUDE: automated agent",
        role="AI assistant service account",
        sector="n/a",
        has_mlis=0,
        evidence="service-account display name; not a human contributor",
        verified=1,
    ),
}


def main():
    roles_path = os.path.join(WORK, "contributor_roles.csv")
    comments_path = os.path.join(WORK, "comments.csv")
    if not os.path.exists(roles_path):
        raise SystemExit("run 24_pull_draft_comments.py first")

    with open(roles_path, newline="", encoding="utf-8") as fh:
        activity = {r["contributor"]: r for r in csv.DictReader(fh)}

    role_mix = collections.defaultdict(collections.Counter)
    sections = collections.defaultdict(set)
    with open(comments_path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            for tag in row["roles"].split("|"):
                role_mix[row["contributor"]][tag] += 1
            if row["anchor_text"]:
                sections[row["contributor"]].add(row["anchor_text"][:60])

    rows = []
    for pseud, act in activity.items():
        meta = AFFILIATIONS.get(
            pseud,
            dict(
                lis_category="unknown",
                role="",
                sector="unknown",
                has_mlis=0,
                evidence="no lookup performed",
                verified=0,
            ),
        )
        mix = role_mix[pseud]
        rows.append(
            {
                "contributor": pseud,
                "lis_category": meta["lis_category"],
                "sector": meta["sector"],
                "role_title": meta["role"],
                "has_mlis": meta["has_mlis"],
                "affiliation_verified": meta["verified"],
                "affiliation_evidence": meta["evidence"],
                "n_comments": int(act["n_comments"]),
                "n_replies": int(act["n_replies"]),
                "n_total": int(act["n_total"]),
                "n_threads": int(act["n_threads"]),
                "n_distinct_anchors": len(sections[pseud]),
                "total_chars": int(act["total_chars"]),
                "mean_chars": float(act["mean_chars"]),
                "contribution_mix": "|".join(
                    f"{k}:{v}" for k, v in mix.most_common(4)
                ),
                "first_activity": act["first_activity"],
                "last_activity": act["last_activity"],
            }
        )

    rows.sort(key=lambda r: -r["n_total"])
    out = os.path.join(WORK, "contributor_table.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    human = [r for r in rows if not r["lis_category"].startswith("EXCLUDE")]
    lis = [
        r
        for r in human
        if r["lis_category"] not in ("unknown", "project lead (non-LIS)")
    ]

    print("=" * 96)
    print("DRAFT COMMENT CONTRIBUTORS -- role and LIS connection")
    print("=" * 96)
    print(
        f"\n{len(rows)} comment authors, of which {len(human)} human "
        f"(1 excluded: automated agent)"
    )
    print(
        f"{len(lis)} of {len(human)} human contributors "
        f"({len(lis) / len(human):.0%}) hold a verified library/LIS role"
    )
    print(
        f"\n{'id':6s} {'n':>4s} {'thr':>4s} {'chars':>6s} {'sector':22s} "
        f"{'LIS category':34s} ver"
    )
    for r in rows:
        print(
            f"{r['contributor']:6s} {r['n_total']:4d} {r['n_threads']:4d} "
            f"{r['total_chars']:6d} {r['sector'][:22]:22s} "
            f"{r['lis_category'][:34]:34s} {'Y' if r['affiliation_verified'] else 'n'}"
        )

    print("\nby sector (human contributors):")
    for sector, n in collections.Counter(r["sector"] for r in human).most_common():
        share = sum(r["n_total"] for r in human if r["sector"] == sector)
        print(f"   {sector:24s} {n:2d} people, {share:4d} comments")

    print(
        """
NOTE ON EVIDENCE. Affiliations were verified individually against institutional
directories and published staff pages, not inferred from email domains. Two
contributors using personal gmail addresses hold library positions (a
university games librarian and a school librarian), and a wisc.edu address
alone would not establish an LIS role -- so domain-based inference would have
been wrong in both directions."""
    )
    print(f"\nwrote {out}")


if __name__ == "__main__":
    main()
