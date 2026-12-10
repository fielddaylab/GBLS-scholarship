#!/usr/bin/env python3
"""Coverage check: which summaries have no citation in the live Living Lit Review doc.
Run as the LAST step of every run. Writes results/doc_coverage.csv and prints counts.
Cited = first-author surname within 200 chars of the year in the doc text, or a title fragment match.
Excluded from the to-do list: Out of Scope flagged, no contribution section, source text < 300 words.
"""
import os, re, sys, csv, json, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import live_targets as lt
ROOT = lt.ROOT; D = os.path.join(ROOT, '1_coded_gbls_corpus_articles')
d = lt.fetch()
txt = ''.join(e.get('textRun', {}).get('content', '') for el in d['body']['content'] if 'paragraph' in el for e in el['paragraph']['elements'])
low = txt.lower(); flat = ' '.join(re.sub(r'[^a-z0-9 ]', ' ', low).split())
rows = []
for f in sorted(os.listdir(D)):
    m = re.search(r'\((\w{8})\)', f)
    if not m: continue
    t = open(os.path.join(D, f)).read(); ti = t.split('\n')[0].lstrip('# ').strip()
    au = re.match(r'([a-z]+)(\d{4})', f)
    cited = bool(au and re.search(au.group(1) + r'[^\n]{0,200}' + au.group(2), low))
    w = ' '.join(re.sub(r'[^a-z0-9 ]', ' ', ti.lower().replace('*', '')).split()).split()
    if not cited and len(w) >= 8: cited = ' '.join(w[-7:]) in flat or ' '.join(w[6:13]) in flat
    pc = t.split('# Potential Contributions to Review')[1].split('# Audit Provenance')[0] if '# Potential Contributions to Review' in t else ''
    hs = re.findall(r'^## (.+)$', pc, re.M)
    sp = os.path.join(ROOT, '0_human_sources', 'source_texts', f[:-3] + '.txt')
    sw = len(open(sp).read().split()) if os.path.exists(sp) else -1
    excl = 'Out of Scope' in hs or not [h for h in hs if h not in ('Productive Incongruences', 'Out of Scope')] or 0 <= sw < 300
    rows.append(dict(key=m.group(1), file=f, cited=cited, excluded=excl, title=ti[:140]))
os.makedirs(os.path.join(ROOT, 'results'), exist_ok=True)
with open(os.path.join(ROOT, 'results', 'doc_coverage.csv'), 'w', newline='') as fh:
    w_ = csv.DictWriter(fh, fieldnames=list(rows[0])); w_.writeheader(); w_.writerows(rows)
todo = [r for r in rows if not r['cited'] and not r['excluded']]
print(f'{len(rows)} summaries | cited {sum(r["cited"] for r in rows)} | uncited+excluded {sum(1 for r in rows if not r["cited"] and r["excluded"])} | TO INTEGRATE {len(todo)}')
