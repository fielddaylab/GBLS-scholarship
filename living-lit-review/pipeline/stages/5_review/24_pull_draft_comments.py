#!/usr/bin/env python3
"""Pull Google Doc comments on the public draft, de-identified.

Mirrors the treatment of the online summary reviews: contributors are
pseudonymised (C001, C002, ...) in everything committed, and the name/email
mapping is written to a separate file that stays OUT of git.

    /opt/data/.venv-gws/bin/python analysis/24_pull_draft_comments.py

Writes, under data/raw/draft_comments/:
  comments.csv          de-identified, one row per comment or reply (COMMITTED)
  contributor_roles.csv  per-contributor activity profile (COMMITTED)
  contributor_map.csv    pseudonym -> real name/email (GITIGNORED)

WHY DE-IDENTIFY

The summary reviews are committed with rater_id pseudonyms because the
repository is a research artefact that will be shared, and rater identity is
not needed to reproduce any result. Draft comments are the same kind of data:
the analysis needs to know that one person left 116 comments across 14
sections, not which person. The mapping is kept locally so David can still
resolve names for authorship decisions.

NOTE ON SCOPE: this script only records what the Drive API reports. It does not
infer anyone's professional background -- see 25_contributor_affiliations.py,
which does that separately and marks every finding as verified or unverified.
"""

from __future__ import annotations

import csv
import os
import re
import sys

from google.oauth2 import service_account
from googleapiclient.discovery import build

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..", "..", "..")
OUT = os.path.join(REPO, "human-in-the-loop-study", "data", "raw", "draft_comments")
SA = "/opt/data/google_service_account.json"
DOC_ID = "1H1GukYCMkcPLsB6_aDUxkmjSB2D8W4H2"

FIELDS = (
    "comments(id,author(displayName,emailAddress),content,quotedFileContent,"
    "createdTime,modifiedTime,resolved,replies(id,author(displayName,"
    "emailAddress),content,createdTime)),nextPageToken"
)


def fetch_all():
    creds = service_account.Credentials.from_service_account_file(
        SA, scopes=["https://www.googleapis.com/auth/drive.readonly"]
    )
    service = build("drive", "v3", credentials=creds)
    comments, token = [], None
    while True:
        response = (
            service.comments()
            .list(fileId=DOC_ID, fields=FIELDS, pageSize=100, pageToken=token)
            .execute()
        )
        comments.extend(response.get("comments", []))
        token = response.get("nextPageToken")
        if not token:
            break
    return comments


def classify(text):
    """Rough functional role of a comment, from its own wording.

    Deliberately crude and reported as such: these are keyword heuristics for
    describing the distribution of contribution types, not a validated coding
    scheme. The comment text is committed so anyone can re-code it properly.
    """
    lowered = (text or "").lower()
    tags = []
    if re.search(r"\b(cite|citation|reference|doi|et al|should cite|add .*\bsource)", lowered):
        tags.append("citation")
    if re.search(r"\b(typo|grammar|spelling|wording|awkward|comma|sentence)", lowered):
        tags.append("copyedit")
    if re.search(r"\b(section|structure|move|reorganis|reorganiz|heading|order)", lowered):
        tags.append("structure")
    if re.search(r"\b(define|definition|glossary|term|terminology)", lowered):
        tags.append("definition")
    if re.search(r"\b(disagree|not accurate|incorrect|wrong|misleading|overstat)", lowered):
        tags.append("correction")
    if re.search(r"\b(suggest|consider|maybe|recommend|could add|what about)", lowered):
        tags.append("suggestion")
    if re.search(r"\b(my library|we do|in our|at my|our library|i run|i teach|i work)", lowered):
        tags.append("practitioner_experience")
    if re.search(r"\b(question|unclear|confus|what do you mean|not sure what)", lowered):
        tags.append("question")
    return tags or ["general"]


def main():
    if not os.path.exists(SA):
        sys.exit(f"missing service account at {SA}")

    comments = fetch_all()
    print(f"top-level comments fetched: {len(comments)}")

    # stable pseudonyms, assigned by first appearance so the ids are reproducible
    identities = {}

    def pseudo(author):
        email = (author or {}).get("emailAddress") or ""
        name = (author or {}).get("displayName") or ""
        key = email.lower() or name.lower()
        if not key:
            key = "__anonymous__"
        if key not in identities:
            identities[key] = {
                "pseudonym": f"C{len(identities) + 1:03d}",
                "name": name,
                "email": email,
            }
        return identities[key]["pseudonym"]

    rows = []
    for comment in comments:
        anchor = (comment.get("quotedFileContent") or {}).get("value") or ""
        rows.append(
            {
                "comment_id": comment.get("id", ""),
                "parent_id": "",
                "kind": "comment",
                "contributor": pseudo(comment.get("author")),
                "created": comment.get("createdTime", ""),
                "resolved": int(bool(comment.get("resolved"))),
                "anchor_text": anchor.replace("\n", " ")[:300],
                "text": (comment.get("content") or "").replace("\n", " "),
                "n_chars": len(comment.get("content") or ""),
                "roles": "|".join(classify(comment.get("content"))),
            }
        )
        for reply in comment.get("replies", []) or []:
            rows.append(
                {
                    "comment_id": reply.get("id", ""),
                    "parent_id": comment.get("id", ""),
                    "kind": "reply",
                    "contributor": pseudo(reply.get("author")),
                    "created": reply.get("createdTime", ""),
                    "resolved": int(bool(comment.get("resolved"))),
                    "anchor_text": anchor.replace("\n", " ")[:300],
                    "text": (reply.get("content") or "").replace("\n", " "),
                    "n_chars": len(reply.get("content") or ""),
                    "roles": "|".join(classify(reply.get("content"))),
                }
            )

    os.makedirs(OUT, exist_ok=True)

    with open(os.path.join(OUT, "comments.csv"), "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    # the mapping -- gitignored
    with open(
        os.path.join(OUT, "contributor_map.csv"), "w", newline="", encoding="utf-8"
    ) as fh:
        writer = csv.writer(fh)
        writer.writerow(["pseudonym", "name", "email"])
        for value in sorted(identities.values(), key=lambda v: v["pseudonym"]):
            writer.writerow([value["pseudonym"], value["name"], value["email"]])

    # per-contributor role profile
    import collections

    profile = collections.defaultdict(
        lambda: {
            "n_comments": 0,
            "n_replies": 0,
            "chars": 0,
            "roles": collections.Counter(),
            "first": "",
            "last": "",
            "threads": set(),
        }
    )
    for row in rows:
        entry = profile[row["contributor"]]
        entry["n_comments" if row["kind"] == "comment" else "n_replies"] += 1
        entry["chars"] += row["n_chars"]
        for role in row["roles"].split("|"):
            entry["roles"][role] += 1
        created = row["created"]
        entry["first"] = min(entry["first"], created) if entry["first"] else created
        entry["last"] = max(entry["last"], created)
        entry["threads"].add(row["parent_id"] or row["comment_id"])

    role_rows = []
    for pseud, entry in sorted(profile.items()):
        total = entry["n_comments"] + entry["n_replies"]
        role_rows.append(
            {
                "contributor": pseud,
                "n_comments": entry["n_comments"],
                "n_replies": entry["n_replies"],
                "n_total": total,
                "n_threads": len(entry["threads"]),
                "total_chars": entry["chars"],
                "mean_chars": round(entry["chars"] / total, 1) if total else 0,
                "top_roles": "|".join(r for r, _ in entry["roles"].most_common(3)),
                "first_activity": entry["first"][:10],
                "last_activity": entry["last"][:10],
            }
        )

    with open(
        os.path.join(OUT, "contributor_roles.csv"), "w", newline="", encoding="utf-8"
    ) as fh:
        writer = csv.DictWriter(fh, fieldnames=list(role_rows[0].keys()))
        writer.writeheader()
        writer.writerows(sorted(role_rows, key=lambda r: -r["n_total"]))

    print(f"\nrows written: {len(rows)} ({sum(1 for r in rows if r['kind']=='comment')} comments, "
          f"{sum(1 for r in rows if r['kind']=='reply')} replies)")
    print(f"distinct contributors: {len(identities)}")
    print(f"\nwrote {OUT}/comments.csv")
    print(f"wrote {OUT}/contributor_roles.csv")
    print(f"wrote {OUT}/contributor_map.csv  (GITIGNORED -- holds names/emails)")

    print(f"\n{'contributor':12s} {'cmts':>5s} {'repl':>5s} {'thr':>4s} {'chars':>7s}  top roles")
    for row in sorted(role_rows, key=lambda r: -r["n_total"])[:25]:
        print(
            f"{row['contributor']:12s} {row['n_comments']:5d} {row['n_replies']:5d} "
            f"{row['n_threads']:4d} {row['total_chars']:7d}  {row['top_roles']}"
        )


if __name__ == "__main__":
    main()
