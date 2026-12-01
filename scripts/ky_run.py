import json, re, time, os, hashlib
from ky_search import search
from ky_parse import parse
from match import relevant, norm
GENERIC=set("""the a new life center centers counseling services service behavioral health healthcare mental recovery treatment
family community care clinic clinics comprehensive kentucky ky louisville lexington northern southern eastern western central
first second 2nd regional medical hospital addiction substance abuse program programs house home inc llc of and for st saint
united christian hope grace better bright chance outreach wellness associates group psychiatric psychology""".split())
def clean(n):
    n=re.sub(r'\(.*?\)',' ',n)
    n=re.sub(r'[^A-Za-z0-9&\' ]',' ',n)
    n=re.sub(r'\b(inc|llc|pllc|psc|corp|corporation|co|ltd)\b\.?','',n,flags=re.I)
    return re.sub(r'\s+',' ',n).strip()
def terms(n):
    w=clean(n).split(); out=[]
    if w: out.append(' '.join(w))
    if len(w)>3: out.append(' '.join(w[:3]))
    if len(w)>2: out.append(' '.join(w[:2]))
    if len(w)>1 and w[0].lower() not in GENERIC and len(w[0])>=4: out.append(w[0])
    seen=[]; [seen.append(t) for t in out if t not in seen]; return seen
def fetch(t):
    p='raw/kyhtml/'+hashlib.md5(t.upper().encode()).hexdigest()+'.html'
    if os.path.exists(p): return open(p).read()
    for a in range(3):
        try: u,h=search(t); open(p,'w').write(h); time.sleep(0.7); return h
        except Exception as e: print('err',e,flush=True); time.sleep(5)
    return ''
recs=json.load(open('raw/KY.json'))
names=sorted({r['name1'] for r in recs})
cache={}
if os.path.exists('raw/ky_ucc2.json'): cache=json.load(open('raw/ky_ucc2.json'))
for i,n in enumerate(names):
    if n in cache: continue
    res={'tried':[], 'term':None, 'filings':[]}
    for t in terms(n):
        res['tried'].append(t)
        f=[x for x in parse(fetch(t)) if relevant(t,x['debtor'],clean(n))]
        if f: res['term']=t; res['filings']=f; break
    cache[n]=res
    print(i,len(names),n,'->',res['term'],len(res['filings']),flush=True)
    if i%10==0: json.dump(cache,open('raw/ky_ucc2.json','w'))
json.dump(cache,open('raw/ky_ucc2.json','w')); print('DONE',flush=True)
