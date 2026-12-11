#!/usr/bin/env python3
"""Map each article's contribution headings onto the live section targets; report what cannot be mapped.

Usage: normalize_targets.py [--fix]   (--fix rewrites drifted headings in place when the mapping is unambiguous)
Drift seen in the corpus: snake_case / underscore variants, schema field names used as headings,
renamed sections, invented names. Aliases below are judgement calls made 2026-12-10; extend as needed.
"""
import os, re, sys, difflib, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, '1_coded_gbls_corpus_articles')
TG = [l[3:].strip() for l in open(os.path.join(ROOT, '0_human_sources', 'live_section_targets.md')) if l.startswith('## ')]
key = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
CAN = {key(t): t for t in TG}
ALIAS = {  # normalized drifted name -> canonical live heading
 'learningandliteracy': 'Instruction, Orientation, and Information Literacy',
 'discoveryandadvisory': 'Description, Discovery, and Games Advisory',
 'discoverydescriptionandgamesadvisory': 'Description, Discovery, and Games Advisory',
 'institutionalcapacity': 'Build Institutional Capacity and Sustainable Service Models',
 'institutionalcapacityandsustainableservicemodels': 'Build Institutional Capacity and Sustainable Service Models',
 'professionalcapacity': 'Professional Practice, Education, and Training Gaps',
 'programmingandfacilitation': 'Programming Formats and Service Models',
 'culturalheritageandresearch': 'Games as Cultural Media and Heritage',
 'culturalstewardshipandpreservation': 'Games as Cultural Media and Heritage',
 'culturalstewardshipandresearch': 'Games as Cultural Media and Heritage',
 'gamesasculturalmedia': 'Games as Cultural Media and Heritage',
 'gamecreation': 'Game Design Workshops, Jams, and Participatory Creation',
 'gamecreationandmaking': 'Game Design Workshops, Jams, and Participatory Creation',
 'gamecreationandfacilitation': 'Game Design Workshops, Jams, and Participatory Creation',
 'gameliteracy': 'Instruction, Orientation, and Information Literacy',
 'serviceecology': 'Cross-Cutting Conditions for Effective Games-Based Library Services',
 'serviceecologies': 'Cross-Cutting Conditions for Effective Games-Based Library Services',
 'socialequityandaccess': 'Equity, Accessibility, and Participation Gaps',
 'communityandinclusion': 'Community, Belonging, Wellness, and the Public Commons',
 'outreachandpartnerships': 'Outreach, Participation, and New Audiences',
 'outreachandpartnerhips': 'Outreach, Participation, and New Audiences',
 'serviceconditionsandinstitutionalcontext': 'Ground Services in Purpose, Audience, and Institutional Context',
 'serviceconditionsandinstitutionalcapacity': 'Build Institutional Capacity and Sustainable Service Models',
 'informationbehaviorandpractice': 'Libraries, Public Knowledge, and the Contemporary Information Environment',
 'educationaldigitalescaperooms': 'Escape Rooms and Breakout Games',
 'evaluationadaptanddecidewhattosustain': 'Evaluate, Adapt, and Decide What to Sustain',
 'selectdescribeandprovideaccesstoappropriategames': 'Select, Describe, and Provide Access to CuratedAppropriate Games',
 'gamesformats': None, 'gameformats': None, 'gameformat': None, 'serviceconditionsaddressed': None,
 'servicearea': None, 'conceptualtheme': None, 'intendedoutcome': None,   # schema fields, not sections
 'fandomfestivalsandpopcultureevents': 'Fandom Festivals and Pop-Culture Events',
 'conceptualterraingamesplayandlibraryservice': 'Conceptual Terrain: Games, Play, and Library Service',
}
SKIP = {'productiveincongruences', 'outofscope'}
def canon(h):
    k = key(h)
    if k in SKIP or k in CAN: return CAN.get(k, h), 'ok'
    if k in ALIAS: return (ALIAS[k], 'alias') if ALIAS[k] else (None, 'schema-field')
    m = difflib.get_close_matches(k, list(CAN), 1, 0.88)
    return (CAN[m[0]], 'fuzzy') if m else (None, 'unmapped')

def run(fix=False):
    rep = {}; changed = 0
    for f in sorted(os.listdir(D)):
        if not f.endswith('.md') or f == 'template.md': continue
        t = open(os.path.join(D, f)).read(); new = t
        if '# Potential Contributions to Review' not in t: rep.setdefault('malformed', []).append(f); continue
        for h in re.findall(r'^## (.+)$', t.split('# Potential Contributions to Review')[1].split('# Audit Provenance')[0], re.M):
            c, st = canon(h.strip())
            if st != 'ok':
                rep.setdefault(st, []).append((f, h))
                if fix and c and st in ('alias', 'fuzzy'): new = new.replace('\n## ' + h + '\n', '\n## ' + c + '\n')
        if new != t: open(os.path.join(D, f), 'w').write(new); changed += 1
    return rep, changed
if __name__ == '__main__':
    rep, ch = run('--fix' in sys.argv)
    for k, v in rep.items(): print(k, len(v))
    for k in ('schema-field', 'unmapped', 'malformed'):
        for x in rep.get(k, []): print(' ', k, x)
    print('files changed', ch)
