#!/usr/bin/env bash
# Publish the historical versions (v0.1, v0.2) so their citation URLs resolve.
#
# WHY THIS IS NOT JUST `mike deploy v0.1`
#
# v0.1 and v0.2 predate the site entirely: those tags contain no mkdocs.yml, no
# index page, no changelog — only `3_outputs/manuscript.md`. Checking the tag out
# and building it produces nothing, which is why both citation URLs 404 today.
#
# So each historical manuscript is built with the CURRENT site configuration: the
# text is exactly what that tag contained, byte for byte from `git show`, while
# the navigation, styling and version switcher are today's. That trade is
# deliberate and stated on each page, because a resolving citation is worth more
# than an authentic 2026-06 stylesheet, and the alternative is a dead link in a
# published citation.
#
# WHAT IS DELIBERATELY DISABLED on historical versions:
#   - comments. Discussion threads are keyed on pathname, so letting readers
#     comment on an archived version would split a conversation across versions
#     of a passage that may no longer exist.
#   - the section split. Those versions were never published per-section, and
#     inventing section pages for them would fabricate structure.
#   - needs-resolution, provenance, integration log. None of it existed then.
#
# LINKS OUT OF AN ARCHIVED VERSION MUST BE SITE-ABSOLUTE. index.html sits at
# /<tag>/ while manuscript/index.html sits at /<tag>/manuscript/, so a single
# relative prefix cannot serve both: ../../latest/ resolves correctly from the
# manuscript page and escapes the site root from the home page. The first run
# shipped exactly that bug -- three buttons on each archived home page 404'd.
#
#   ./living-lit-review/pipeline/publish-historical.sh v0.1 v0.2

set -euo pipefail
cd "$(dirname "$0")/../.."

MIKE="${MIKE:-/opt/data/cache/scratch/mkdocsenv/bin/mike}"
PATH="$(dirname "$MIKE"):$PATH"
export PATH NO_MKDOCS_2_WARNING=1

for TAG in "$@"; do
  echo "════ $TAG"

  SRC="$(git show "${TAG}:3_outputs/manuscript.md" 2>/dev/null || true)"
  if [ -z "$SRC" ]; then
    echo "  no 3_outputs/manuscript.md at $TAG — skipping" >&2
    continue
  fi

  DATE="$(git for-each-ref "refs/tags/$TAG" --format='%(taggerdate:short)')"
  # mike resolves the remote and the latest commit from git in its working
  # directory, so the staging tree has to live INSIDE the repository. A mktemp
  # dir under /tmp fails with "not a git repository".
  STAGE=".historical-build/$TAG"
  rm -rf "$STAGE"; mkdir -p "$STAGE"
  trap 'rm -rf .historical-build' EXIT

  # Current site furniture, historical text.
  cp -r living-lit-review/output "$STAGE/output"
  cp living-lit-review/mkdocs.yml "$STAGE/mkdocs.yml"
  mkdir -p "$STAGE/pipeline"
  cp -r living-lit-review/pipeline/tools "$STAGE/pipeline/tools"

  # Drop everything that did not exist at this tag.
  rm -rf "$STAGE/output/sections" \
         "$STAGE/output/needs-resolution.md" \
         "$STAGE/output/integration-log.md" \
         "$STAGE/output/definitions-provenance.md" \
         "$STAGE/output/provenance" \
         "$STAGE/output/provenance.md"

  printf '%s' "$SRC" > "$STAGE/output/manuscript.md"

  # Banner: say plainly that this is an archived version, so a reader who lands
  # here from a citation is not misled into thinking it is current.
  python3 - "$STAGE/output/manuscript.md" "$TAG" "$DATE" <<'PY'
import sys
path, tag, date = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(path, encoding="utf-8").read()
banner = (
    "---\ncomments: false\n---\n\n"
    f"> **Archived version {tag}, published {date}.** This is the text as it stood\n"
    f"> at {tag}, preserved so that citations of it resolve. It is **not** the current\n"
    "> review — read the [current version](/GBLS-scholarship/latest/manuscript/), or see\n"
    "> [how to cite](/GBLS-scholarship/latest/citation/) any version. The page styling is the\n"
    f"> current site's; only the text is historical. Comments are disabled on\n"
    "> archived versions so that discussion stays on the current text.\n\n"
)
open(path, "w", encoding="utf-8").write(banner + text)
PY

  # A home page for the archived version, replacing the current one.
  cat > "$STAGE/output/index.md" <<EOF
---
comments: false
---

# Games-Based Library Services — archived version $TAG

This is an **archived version** of the living literature review, published
$DATE and preserved so that citations of it resolve.

[Read $TAG](manuscript.md){ .md-button .md-button--primary }
[Current version](/GBLS-scholarship/latest/manuscript/){ .md-button }
[How to cite](/GBLS-scholarship/latest/citation/){ .md-button }

It is not the current review. Later versions add, revise and in places
contradict this text. Use the version selector at the top of the page to move
between versions.

Only the text here is historical; the page styling and navigation are the
current site's, because $TAG predates the site and carried no layout of its own.
EOF

  # Nav: just the two pages that exist for a historical version.
  python3 - "$STAGE/mkdocs.yml" <<'PY'
import re, sys
path = sys.argv[1]
text = open(path, encoding="utf-8").read()
text = re.sub(r"^nav:\n(?:[ \t]+.*\n)+", "nav:\n  - Home: index.md\n  - Manuscript: manuscript.md\n", text, flags=re.M)
text = re.sub(r"^not_in_nav: \|\n(?:[ \t]+.*\n)+", "", text, flags=re.M)
# print-site has nothing to exclude here
text = text.replace("      exclude:\n        - index.md\n        - sections/index.md\n", "")
open(path, "w", encoding="utf-8").write(text)
PY

  mike deploy --push --config-file "$STAGE/mkdocs.yml" \
      --branch gh-pages "$TAG" 2>&1 | tail -3

  rm -rf "$STAGE"
  echo "  published $TAG"
done

echo
echo "versions now on the site:"
( cd living-lit-review && mike list )
