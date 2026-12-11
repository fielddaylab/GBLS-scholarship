"""Build-time hook: the manuscript has one H1 per section; Material only builds a sidebar outline when the page
has a single H1. Nest every heading under the title for the site build only. The source file is not changed."""
import re
def on_page_markdown(markdown, page, config, files):
    if not page.file.src_uri.endswith('manuscript.md'): return markdown
    out, seen, fence = [], False, False
    for line in markdown.split('\n'):
        if line.startswith('```'): fence = not fence
        m = None if fence else re.match(r'^(#{1,5}) (.*)$', line)
        if m:
            if not seen: seen = True; out.append(line); continue
            out.append('#' + line)
        else: out.append(line)
    return '\n'.join(out)
