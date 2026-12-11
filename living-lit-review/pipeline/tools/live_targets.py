#!/usr/bin/env python3
"""Rebuild 0_human_sources/live_section_targets.md from the LIVE Living Lit Review Google Doc.

The live doc is the source of truth for contribution targets. Run this at the start of every
Stage 1 / Stage 2 / integration run. Needs the Drive service-account helper (GDRIVE_SA_DIR,
default /opt/data/profiles/joshua) that provides gdrive_sa.tok().
"""
import os, sys, json, urllib.request
DOC = os.environ.get('LIVE_DOC_ID', '1r948It6D2X8LhVmJU-C-Z9ab2WJyssEocWTk1HqVByc')
sys.path.insert(0, os.environ.get('GDRIVE_SA_DIR', '/opt/data/profiles/joshua'))
import gdrive_sa as g
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NON_TARGET = {'Abstract', 'References', 'Conclusion'}

def fetch():
    r = urllib.request.Request(f'https://docs.googleapis.com/v1/documents/{DOC}?suggestionsViewMode=PREVIEW_WITHOUT_SUGGESTIONS',
                               headers={'Authorization': 'Bearer ' + g.tok()})
    return json.load(urllib.request.urlopen(r))

def headings(d):
    out = []
    for el in d['body']['content']:
        p = el.get('paragraph')
        if not p: continue
        st = p['paragraphStyle'].get('namedStyleType', '')
        if st.startswith('HEADING'):
            t = ''.join(e.get('textRun', {}).get('content', '') for e in p['elements']).strip()
            if t: out.append((int(st[-1]), t, el['startIndex']))
    return out

if __name__ == '__main__':
    d = fetch(); H = headings(d)
    lines = ['# Live section targets (generated from the Living Lit Review Google Doc)',
             f'# doc={DOC} revision={d["revisionId"]}', '# One `##` line per valid contribution target. Do not hand-edit; rerun tools/live_targets.py.', '']
    for lvl, t, _ in H:
        if t not in NON_TARGET: lines.append(f'## {t}')
    open(os.path.join(ROOT, '0_human_sources', 'live_section_targets.md'), 'w').write('\n'.join(lines) + '\n')
    print(len(H), 'headings written; revision', d['revisionId'][:12])
