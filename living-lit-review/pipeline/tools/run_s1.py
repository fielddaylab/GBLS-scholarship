import os,re,json,io,requests,sys,datetime
from concurrent.futures import ThreadPoolExecutor
from pypdf import PdfReader
R='/opt/data/GBLS-scholarship/'; W='/opt/data/workspace/gbls-new/'
MODEL='qwen4-35b-a3b-w4a16'
ZH={'Zotero-API-Key':os.environ['ZOTERO_API_KEY']}; ZB='https://api.zotero.org/groups/5899078'
LLM='http://10.130.0.208:8000/v1/chat/completions'; LH={'X-Fleet-App':'hermes-joshua'}
rd=lambda p:open(R+p).read()
TPL=rd('1_coded_gbls_corpus_articles/template.md'); SCH=rd('0_human_sources/metadata-schema-and-lexicon.md'); RUB=rd('0_human_sources/summary_review_rubric.md')
MS=rd('0_human_sources/live_section_targets.md'); HEADS='\n'.join(l for l in MS.split('\n') if l.startswith('## '))
EX=rd('prompt_library/extract_one_article.md'); CO=rd('prompt_library/code_one_article.md')
d=json.load(open(W+'newdiff.json')); att=json.load(open(W+'attdates.json'))
import glob
_done={re.search(r'\((\w{8})\)',os.path.basename(f)).group(1) for f in glob.glob(R+'1_coded_gbls_corpus_articles/*.md') if re.search(r'\((\w{8})\)',f)}
keys=[k for k in d['withpdf'] if k in att and k not in _done and k!='48STQBDB']
AUD='''# Audit Provenance

Audited: no
Audited_By: not audited
Audit_Action: not audited
Audit_Notes: n/a
Sampled_For_Quality: no
'''
HD=['# Objective Metadata','# Structured Extraction','# Summary','# Subjective Metadata','# Potential Contributions to Review']
def norm(full):
    L=full.split('\n')
    if not L[0].startswith('# '): L[0]='# '+L[0].strip()
    t='\n'.join(L)
    t=re.sub(r'^(Citation_Key: [^\n(]*?)\(\w{8}\)\s*$',r'\1',t,flags=re.M)
    t=re.sub(r'^(Better_BibTeX_Citation_Key:)[ \t]*(unknown)?[ \t]*$',r'\1 ',t,flags=re.M)
    if '# Audit Provenance' not in t: t=t.rstrip()+'\n\n'+AUD
    return t
def valid(t):
    return all(len(re.findall('^'+h+'$',t,re.M))==1 for h in HD+['# Audit Provenance']) and '[one schema value]' not in t and '[model name]' not in t

def llm(sys_,user):
    for t in range(3):
        try:
            r=requests.post(LLM,headers=LH,json={'model':MODEL,'messages':[{'role':'system','content':sys_},{'role':'user','content':user}],'max_tokens':12000,'temperature':0.2,'chat_template_kwargs':{'enable_thinking':False}},timeout=900)
            return r.json()['choices'][0]['message']['content']
        except Exception as e: err=e
    raise err
def strip(o):
    o=o.strip()
    m=re.match(r'^```(?:markdown|md)?\n(.*)\n```$',o,re.S)
    return m.group(1) if m else o
def work(k):
    try:
        m=d['meta'][k]; au=re.sub(r'[^a-z0-9]','',(m['c'][0] if m['c'] and m['c'][0] else m['t']).lower())[:30]
        yr=(re.search(r'(1[5-9]\d\d|20\d\d)',m['d'] or '') or [''])[0]
        stem=f"{au}{yr}({k})"
        out=R+f'1_coded_gbls_corpus_articles/{stem}.md'
        if os.path.exists(out): return k,'exists'
        att_key=att[k][1]
        pdf=requests.get(f'{ZB}/items/{att_key}/file',headers=ZH).content
        if not pdf.startswith(b'%PDF'): return k,'nopdf'
        txt='\n\n'.join((p.extract_text() or '') for p in PdfReader(io.BytesIO(pdf)).pages)
        if len(txt.split())<300: return k,f'short_text({len(txt.split())}w)'
        open(R+f'0_human_sources/source_texts/{stem}.txt','w').write(txt)
        src=txt[:150000]
        u1=f"STEM: {stem}\nZotero_Item_Key: {k}\nAttachment_Key: {att_key}\n\n=== TEMPLATE ===\n{TPL}\n\n=== RUBRIC ===\n{RUB}\n\n=== SOURCE_TEXT ===\n{src}\n\nOutput ONLY the full markdown file content: the title line, then # Objective Metadata, # Structured Extraction, # Summary, exactly per the template headings. No code fences, no commentary."
        e=strip(llm(EX+"\n\nYou cannot read files; all inputs are inline below. Return the file content as your answer.",u1))
        u2=f"STEM: {stem}\n\n=== SCHEMA ===\n{SCH}\n\n=== MANUSCRIPT ## HEADINGS (only valid Target_Section values) ===\n{HEADS}\n\n=== TEMPLATE ===\n{TPL}\n\n=== EXISTING EXTRACTION FILE ===\n{e}\n\n=== SOURCE_TEXT ===\n{src}\n\nOutput ONLY the two sections to append: '# Subjective Metadata' (starting with Coded_By: {MODEL} / joshua, Version: 1.0) and '# Potential Contributions to Review'. No code fences, no commentary, do not repeat the other sections."
        c=strip(llm(CO+"\n\nYou cannot read files; all inputs are inline below. Return only your two sections.",u2))
        full=norm(e.rstrip()+'\n\n'+c+'\n')
        if not valid(full):
            open(W+f'bad_{stem}.md','w').write(full); os.remove(R+f'0_human_sources/source_texts/{stem}.txt'); return k,'BADSTRUCT'
        open(out,'w').write(full)
        return k,'ok '+stem
    except Exception as ex: return k,'ERR '+repr(ex)[:200]
if __name__=='__main__':
    lim=int(sys.argv[1]) if len(sys.argv)>1 else None
    ks=keys[:lim] if lim else keys
    print(len(ks),flush=True)
    with ThreadPoolExecutor(int(os.environ.get('NW','16'))) as ex:
        res=[]
        for r in ex.map(work,ks):
            print(*r,flush=True); res.append(r)
    json.dump(res,open(W+'s1_results.json','w'))
