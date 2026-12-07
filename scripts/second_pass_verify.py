#!/usr/bin/env python3
"""Second pass (v2): DeepSeek verifies every row of the first release against its source FAQ passage. Resumable (jsonl).
Needs the notice FAQs as notices.json ({id: {nom, faq}}, not shipped) and DEEPSEEK_KEY_FILE. Rows kept: v == oui and c >= 85."""
import csv, json, re, sys, os, time, threading, urllib.request
from concurrent.futures import ThreadPoolExecutor
REPO='data/error_codes_v1.csv'
OUT='./verdicts.jsonl'
KEY=open(__import__('os').environ['DEEPSEEK_KEY_FILE']).read().strip()
N=json.load(open('./notices.json'))
LIMIT=int(sys.argv[1]) if len(sys.argv)>1 else 10**9
SYS="""Tu es un contrôleur strict de qualité de données. On te donne un extrait de FAQ française d'une notice d'électroménager et une liste de lignes extraites (code, signification anglaise). Pour CHAQUE ligne, réponds :
- v = "oui" UNIQUEMENT si le passage dit EXPLICITEMENT que CE code précis (affiché par l'appareil comme code d'erreur / défaut / alarme) a CETTE signification (ou une signification équivalente). Sinon "non".
- Réponds "non" si : la signification est déduite d'une procédure ou d'un contexte (le passage cite le code sans le définir) ; la signification est vague ou non informative (error, fault, problem, see manual, contact service sans cause) ; le code n'est pas un code d'erreur (programme, option, réglage, mode, voyant, dureté d'eau, état normal comme « nettoyage en cours ») ; la signification contredit le passage ou concerne un autre code ; le passage définit plusieurs codes et on a mélangé.
- c = confiance de 0 à 100 dans ton verdict.
- k = motif court parmi : ok, inferred, vague, notcode, wrong, absent.
Réponds UNIQUEMENT en JSON strict, une chaîne par ligne au format "index v c k" : {"r":["0 oui 95 ok","1 non 80 inferred"]}"""
def norm(s): return re.sub(r'[\s:.\-_]','',s.lower())
def passage(nid, codes):
    faq=json.loads(N[nid]['faq'] or '[]')
    pairs=[(p.get('question') or '', re.sub(r'<[^>]+>',' ',p.get('reponse') or '')) for p in faq]
    keep=[]
    for q,a in pairs:
        t=(q+' '+a)
        if any(re.search(r'(?<![A-Za-z0-9])'+re.escape(c)+r'(?![A-Za-z0-9])',t,re.I) or norm(c) in norm(t) and len(norm(c))>=3 for c in codes):
            keep.append((q,a))
    if not keep: keep=pairs
    s="\n".join(f"Q: {q}\nR: {a}" for q,a in keep)
    return s[:3500]
rows=list(csv.DictReader(open(REPO,encoding='utf-8')))
by={}
for k,r in enumerate(rows): by.setdefault(r['source_url'].split('/')[4],[]).append((k,r))
done=set()
if os.path.exists(OUT):
    for l in open(OUT):
        done.add(json.loads(l)['nid'])
lock=threading.Lock(); tot=[0,0,0]
def work(nid):
    if (tot[0]*0.30+tot[1]*0.006+tot[2]*1.20)/1e6>2.6: return
    items=by[nid]
    lines="\n".join(f'{i}. code="{r["code"]}" ; meaning="{r["meaning"]}"' for i,(k,r) in enumerate(items))
    user=f"Extrait de FAQ ({N[nid]['nom']}) :\n{passage(nid,[r['code'] for k,r in items])}\n\nLignes à vérifier :\n{lines}"
    body=json.dumps({"model":"deepseek-flash","temperature":0,"response_format":{"type":"json_object"},"max_tokens":600,
      "messages":[{"role":"system","content":SYS},{"role":"user","content":user}]}).encode()
    for att in range(4):
        try:
            rq=urllib.request.Request("https://api.deepseek.com/chat/completions",body,{"Authorization":"Bearer "+KEY,"Content-Type":"application/json"})
            j=json.load(urllib.request.urlopen(rq,timeout=120))
            res=json.loads(j['choices'][0]['message']['content'])['r']
            u=j['usage']; hit=u.get('prompt_cache_hit_tokens',0)
            with lock:
                tot[0]+=u['prompt_tokens']-hit; tot[1]+=hit; tot[2]+=u['completion_tokens']
                open(OUT,'a').write(json.dumps({"nid":nid,"rows":[{"row":items[int(p[0])][0],"v":p[1],"c":int(p[2]),"k":p[3]} for p in (z.split() for z in res) if len(p)==4 and 0<=int(p[0])<len(items)]})+"\n")
            return
        except Exception as e:
            time.sleep(3*(att+1)); err=e
    print('FAIL',nid,err,file=sys.stderr)
todo=[n for n in by if n not in done][:LIMIT]
with ThreadPoolExecutor(24) as ex: list(ex.map(work,todo))
print('tokens in/hit/out',tot,'cost USD',(tot[0]*0.30+tot[1]*0.006+tot[2]*1.20)/1e6)
