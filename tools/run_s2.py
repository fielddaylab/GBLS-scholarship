import os,re,json,sys,glob,subprocess,requests
from concurrent.futures import ThreadPoolExecutor
R='/opt/data/GBLS-scholarship/'
MODEL='claude-opus-5'
LLM='http://10.130.0.208:8000/v1/chat/completions'; LH={'X-Fleet-App':'hermes-joshua'}
rd=lambda p:open(R+p).read()
TPL=rd('1_coded_gbls_corpus_articles/template.md'); SCH=rd('0_human_sources/metadata-schema-and-lexicon.md'); RUB=rd('0_human_sources/summary_review_rubric.md')
MS=rd('0_human_sources/live_section_targets.md'); HEADS='\n'.join(l for l in MS.split('\n') if l.startswith('## '))
AU=rd('prompt_library/audit_one_article.md')
HD=['# Objective Metadata','# Structured Extraction','# Summary','# Subjective Metadata','# Potential Contributions to Review','# Audit Provenance']
fs=[l for l in subprocess.check_output(['git','-C',R,'show','--name-only','--format=','c8e98e07'],text=True).split('\n') if '1_coded' in l and l.endswith('.md') and 'template' not in l]
def llm(s,u):
    for t in range(6):
        try:
            r=requests.post(LLM,headers=LH,json={'model':MODEL,'messages':[{'role':'system','content':s},{'role':'user','content':u}],'max_tokens':16000},timeout=1200)
            j=r.json()
            if 'choices' not in j: err=Exception(str(j)[:300]); import time; time.sleep(45); continue
            return j['choices'][0]['message']['content']
        except Exception as e: err=e
    raise err
def work(f):
    try:
        p=R+f; stem=os.path.basename(f)[:-3]; t=open(p).read()
        if re.search(r'^Audited: yes',t,re.M): return stem,'already'
        src=open(R+f'0_human_sources/source_texts/{stem}.txt').read()[:150000]
        low=bool(re.search(r'Confidence: (low|medium)',t)); reason='uncertain (low/medium confidence fields)' if low else 'quality sample'
        u=f"AUDIT REASON: {reason}\nSTEM: {stem}\n\n=== SCHEMA ===\n{SCH}\n\n=== RUBRIC ===\n{RUB}\n\n=== MANUSCRIPT ## HEADINGS ===\n{HEADS}\n\n=== TEMPLATE ===\n{TPL}\n\n=== SOURCE_TEXT ===\n{src}\n\n=== ARTICLE (current file) ===\n{t}\n\nReturn ONLY the complete corrected article file (title line through # Audit Provenance), same structure, no code fences, no commentary. Set Audit Provenance: Audited: yes, Audited_By: claude-opus-5, Audit_Action, Audit_Notes, Sampled_For_Quality: {'no' if low else 'yes'}. Increment Version in Subjective Metadata. Keep Citation_Key without Zotero key in parentheses; leave Better_BibTeX_Citation_Key blank unless already filled."
        o=llm(AU+"\n\nAll inputs are inline; you cannot read files.",u).strip()
        m=re.match(r'^```(?:markdown|md)?\n(.*)\n```$',o,re.S); o=m.group(1) if m else o
        ok=o.startswith('# ') and all(len(re.findall('^'+h+'$',o,re.M))==1 for h in HD) and re.search(r'^Audited: yes',o,re.M) and 'Audited_By' in o
        heads_ok=all(h in {l[3:].strip() for l in MS.split('\n') if l.startswith('## ')}|{'Productive Incongruences','Out of Scope'} for h in re.findall(r'^## (.+)$',o.split('# Potential Contributions to Review')[1].split('# Audit Provenance')[0],re.M))
        if not ok or not heads_ok: 
            open(f'/opt/data/workspace/gbls-new/s2_rejected_{stem}.md','w').write(o); return stem,'REJECTED struct=%s heads=%s'%(bool(ok),heads_ok)
        open(p,'w').write(o.rstrip()+'\n'); return stem,'ok '+(re.search(r'^Audit_Action: (.*)$',o,re.M) or [0,''])[1][:40]
    except Exception as e: return os.path.basename(f),'ERR '+repr(e)[:200]
if __name__=='__main__':
    lim=int(sys.argv[1]) if len(sys.argv)>1 else None
    ks=fs[:lim] if lim else fs
    print(len(ks),flush=True)
    with ThreadPoolExecutor(4) as ex:
        res=[]
        for r in ex.map(work,ks): print(*r,flush=True); res.append(r)
    json.dump(res,open('s2_results.json','w'))
