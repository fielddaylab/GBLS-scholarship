#!/usr/bin/env python3
"""Create a Zotero item from a `suggested-article` issue.

Item 3 of ops/gbls-living-review-site-setup.

Flow: parse the issue form -> extract a DOI (or bare URL) -> look it up in
Crossref -> create the item in the Zotero group's `_Suggested` collection,
tagged `_Suggested` so it is held OUT of the summarization pipeline until a
human removes the tag.

THE GATE is the point of this script. David's rule from the handoff: nothing
enters summarization until a moderator clears it. So the item is created with
BOTH the `_Suggested` tag and membership in the `_Suggested` collection, and is
added to no stage collection. A reviewer removes the tag to release it.

Writes `zotero-result.md`, which the workflow posts back to the issue. Every
outcome -- success, no DOI, Crossref miss, duplicate, API failure -- produces a
readable comment rather than a silent red X in the Actions tab.

Env: ZOTERO_API_KEY, ZOTERO_GROUP_ID, ZOTERO_SUGGESTED_COLLECTION,
     ISSUE_BODY, ISSUE_TITLE, ISSUE_NUMBER, ISSUE_USER
"""
import json
import os
import re
import sys
import typing
import urllib.error
import urllib.parse
import urllib.request

ZOT = "https://api.zotero.org"
CROSSREF = "https://api.crossref.org/works/"
UA = "GBLS-scholarship-suggestion-bot/1.0 (mailto:noreply@fielddaylab.org)"
RESULT = "zotero-result.md"

# A DOI is 10.<registrant>/<suffix>. The trailing class excludes characters that
# are almost always markdown or sentence punctuation rather than part of the DOI.
DOI_RE = re.compile(r"\b(10\.\d{4,9}/[^\s<>\"'()\[\]]+)", re.I)


def emit(text, ok) -> "typing.NoReturn":
    """Write the issue comment and exit. NEVER returns.

    Annotated NoReturn so static analysis knows the guard clauses below
    terminate; without it every post-guard use looks possibly-unbound.
    """
    with open(RESULT, "w") as f:
        f.write(text)
    print(text)
    sys.exit(0 if ok else 1)


def form_field(body, label):
    """Value under a GitHub issue-form '### <label>' heading.

    Issue forms render as '### Label\n\nvalue', so split on headings rather than
    guessing at line offsets.
    """
    if not body:
        return ""
    parts = re.split(r"^###\s+", body, flags=re.M)
    for p in parts:
        lines = p.splitlines()
        if not lines:
            continue
        head = lines[0].strip().rstrip("?").lower()
        if label.lower().rstrip("?") in head:
            val = "\n".join(lines[1:]).strip()
            return "" if val in ("_No response_", "_No response_\n") else val
    return ""


def http_json(url, *, data=None, headers=None, method=None, timeout=30):
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"User-Agent": UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8")), r.status


def crossref_lookup(doi):
    url = CROSSREF + urllib.parse.quote(doi, safe="")
    try:
        d, _ = http_json(url)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise
    return d.get("message")


CROSSREF_TO_ZOTERO = {
    "journal-article": "journalArticle",
    "proceedings-article": "conferencePaper",
    "book": "book",
    "book-chapter": "bookSection",
    "monograph": "book",
    "report": "report",
    "dissertation": "thesis",
    "posted-content": "preprint",
    "dataset": "dataset",
}


def creators(msg):
    out = []
    for role, field in (("author", "author"), ("editor", "editor")):
        for a in msg.get(field) or []:
            if a.get("family"):
                out.append({"creatorType": role,
                            "firstName": a.get("given", ""),
                            "lastName": a["family"]})
            elif a.get("name"):
                out.append({"creatorType": role, "name": a["name"]})
    return out


def issued_date(msg):
    parts = ((msg.get("issued") or {}).get("date-parts") or [[]])[0]
    return "-".join(str(p) for p in parts if p is not None)


def build_item(msg, doi, collection, why, who, issue_no, issue_user):
    typ = CROSSREF_TO_ZOTERO.get((msg.get("type") or "").lower(), "journalArticle")
    title = " ".join(msg.get("title") or []) or "(untitled)"
    container = " ".join(msg.get("container-title") or [])
    item = {
        "itemType": typ,
        "title": title,
        "creators": creators(msg),
        "date": issued_date(msg),
        "DOI": doi,
        "url": msg.get("URL", ""),
        "abstractNote": re.sub(r"<[^>]+>", "", msg.get("abstract") or "").strip(),
        "language": msg.get("language", ""),
        # The holding tag IS the gate. Do not remove it from here.
        "tags": [{"tag": "_Suggested"}, {"tag": "source:github-issue"}],
        "collections": [collection],
        "extra": "Suggested via GitHub issue #%s by @%s\nWhy: %s" % (
            issue_no, issue_user, (why or "(not given)").replace("\n", " ")[:500]),
    }
    if typ == "journalArticle":
        item["publicationTitle"] = container
        item["volume"] = str(msg.get("volume", "") or "")
        item["issue"] = str(msg.get("issue", "") or "")
        item["pages"] = msg.get("page", "") or ""
        isn = msg.get("ISSN") or []
        item["ISSN"] = isn[0] if isn else ""
    elif typ in ("conferencePaper", "bookSection"):
        item["proceedingsTitle" if typ == "conferencePaper" else "bookTitle"] = container
        item["pages"] = msg.get("page", "") or ""
    if who:
        item["extra"] += "\nSuggested by: %s" % who.replace("\n", " ")[:200]
    return item


def find_existing(key, group, doi):
    """Don't create the same DOI twice -- the form invites repeat suggestions.

    Zotero's `q=` full-text search DOES NOT index the DOI field: querying
    `q=10.1016/j.compedu.2012.03.004&qmode=everything` returns rows whose DOI
    does not match at all, so an earlier version of this function silently
    missed the duplicate and created a second item (verified 2026-12-11).

    So page through the library and compare the DOI field directly. ~1,100 items
    at the time of writing = 11 requests at limit=100, which is fine for a
    workflow that runs once per suggestion.

    TRASHED ITEMS MUST BE SKIPPED. `/groups/<id>/items` includes items in the
    trash (`data.deleted == 1`); the group had 20+ such items on 2026-12-11.
    Without this filter, a paper someone had deliberately deleted would be
    reported as "already in the library" and could never be re-suggested.
    """
    target = doi.lower().strip()
    start = 0
    while start < 5000:  # hard stop; a library this size should never need it
        url = ("%s/groups/%s/items?limit=100&start=%d&format=json"
               % (ZOT, group, start))
        try:
            rows, _ = http_json(url, headers={"Zotero-API-Key": key})
        except Exception:
            return None  # fail open: a missed dedupe is better than a hard fail
        if not rows:
            return None
        for r in rows:
            d = r.get("data") or {}
            if str(d.get("deleted") or "") in ("1", "True", "true"):
                continue  # in the trash; treat as absent
            if (d.get("DOI") or "").lower().strip() == target:
                return d.get("key")
        if len(rows) < 100:
            return None
        start += 100
    return None


def main():
    key = os.environ.get("ZOTERO_API_KEY", "").strip()
    group = os.environ.get("ZOTERO_GROUP_ID", "").strip()
    coll = os.environ.get("ZOTERO_SUGGESTED_COLLECTION", "").strip()
    if not (key and group and coll):
        emit(":x: Server misconfiguration: `ZOTERO_API_KEY`, `ZOTERO_GROUP_ID` or "
             "`ZOTERO_SUGGESTED_COLLECTION` is missing from the repository secrets. "
             "No Zotero item was created.", False)

    body = os.environ.get("ISSUE_BODY", "") or ""
    issue_no = os.environ.get("ISSUE_NUMBER", "?")
    issue_user = os.environ.get("ISSUE_USER", "unknown")
    ref = form_field(body, "DOI or URL") or body
    why = form_field(body, "Why does it belong in the review")
    who = form_field(body, "Your name or affiliation")

    m = DOI_RE.search(ref) or DOI_RE.search(body)
    if not m:
        emit(":warning: **No DOI found**, so nothing was added to Zotero.\n\n"
             "I looked in the *DOI or URL* field and the rest of the issue for a "
             "pattern like `10.1234/abcd`. If this resource has no DOI, a "
             "moderator will need to add it to Zotero by hand.\n\n"
             "> What I read: `%s`" % (ref[:300].replace("`", "'") or "(empty)"), False)

    doi = m.group(1).rstrip(".,;)")
    try:
        msg = crossref_lookup(doi)
    except Exception as e:
        emit(":x: Crossref lookup for `%s` failed: `%s: %s`. Nothing was added; "
             "re-label the issue to retry." % (doi, type(e).__name__, e), False)
    if not msg:
        emit(":warning: Crossref has no record for `%s`, so nothing was added to "
             "Zotero. Check the DOI, or a moderator can add the item by hand." % doi,
             False)

    dup = find_existing(key, group, doi)
    if dup:
        emit(":information_source: **Already in the library** — `%s` is item "
             "[`%s`](https://www.zotero.org/groups/%s/items/%s). No duplicate was "
             "created." % (doi, dup, group, dup), True)

    item = build_item(msg, doi, coll, why, who, issue_no, issue_user)
    try:
        resp, _ = http_json(
            "%s/groups/%s/items" % (ZOT, group),
            data=json.dumps([item]).encode(),
            headers={"Zotero-API-Key": key, "Content-Type": "application/json"},
            method="POST")
    except Exception as e:
        detail = ""
        if isinstance(e, urllib.error.HTTPError):
            detail = e.read().decode("utf-8", "replace")[:300]
        emit(":x: Zotero rejected the item for `%s`: `%s: %s` %s" % (
            doi, type(e).__name__, e, detail), False)

    ok = (resp.get("successful") or {})
    failed = (resp.get("failed") or {})
    if failed:
        emit(":x: Zotero reported a failure for `%s`: `%s`" % (
            doi, json.dumps(failed)[:400]), False)
    if not ok:
        emit(":x: Zotero returned no created item for `%s` and no error. Nothing "
             "to show; check the run log." % doi, False)

    created = list(ok.values())[0]
    ikey = created["key"]
    title = created["data"].get("title", "(untitled)")
    emit(
        ":white_check_mark: **Added to Zotero, held for review.**\n\n"
        "- **%s**\n"
        "- DOI: `%s`\n"
        "- Item: [`%s`](https://www.zotero.org/groups/%s/items/%s)\n"
        "- Collection: `_Suggested`\n"
        "- Tag: `_Suggested`\n\n"
        "This item is **not** in the summarization pipeline yet. A moderator "
        "(David or a delegate) must remove the `_Suggested` tag to release it."
        % (title, doi, ikey, group, ikey), True)


if __name__ == "__main__":
    main()
