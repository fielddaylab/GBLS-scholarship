#!/usr/bin/env python3
"""Append one provenance record when a sentence is inserted into 3_outputs/manuscript.md.
Usage: record_sentence.py --id s0412 --version v0.3 --section "Escape Rooms and Breakout Games" \
         --sources KEY1,KEY2 --author claude-opus-5 --audited-by <model|human:name|""> --rationale "why"
"""
import argparse, csv, os, datetime
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '3_outputs', 'provenance', 'sentences.csv')
F = ['sentence_id','version_added','section','source_keys','author','audited_by','rationale','date']
a = argparse.ArgumentParser()
for k in ('id','version','section','sources','author','rationale'): a.add_argument('--'+k, required=True)
a.add_argument('--audited-by', default='')
x = a.parse_args()
row = dict(sentence_id=x.id, version_added=x.version, section=x.section, source_keys=x.sources, author=x.author,
           audited_by=x.audited_by, rationale=x.rationale, date=datetime.date.today().isoformat())
new = not os.path.exists(P) or os.path.getsize(P) == 0
with open(P, 'a', newline='') as f:
    w = csv.DictWriter(f, fieldnames=F)
    if new: w.writeheader()
    w.writerow(row)
print('recorded', x.id)
