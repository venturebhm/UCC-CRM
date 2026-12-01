import json, re, datetime, collections, hashlib
from classify import classify, LABELS
from match import norm
TODAY=datetime.datetime(2026,11,30)
def dt(s):
    try: return datetime.datetime.strptime(s.split(' ')[0],'%m/%d/%Y')
    except: return None
def svc(r,code): 
    for s in r['services']:
        if s['f2']==code: return s['f3']
    return ''
ucc={'KY':json.load(open('raw/ky_ucc2.json'))}
orgs={}
for st in ['KY','IN','OH']:
    for r in json.load(open(f'raw/{st}.json')):
        key=st+'|'+r['name1'].strip()
        o=orgs.setdefault(key,{'id':hashlib.md5(key.encode()).hexdigest()[:10],'state':st,'name':r['name1'].strip(),'sites':[],'own':svc(r,'FOP'),'care':set(),'setting':set(),'hosp':False})
        if any(x['addr']==r['street1'] and x['n2']==(r.get('name2') or '') for x in o['sites']): continue
        o['sites'].append({'n2':r.get('name2') or '','addr':r['street1'],'city':r['city'],'zip':r['zip'],'phone':r.get('phone') or '','web':r.get('website') or ''})
        for x in svc(r,'TC').split('; '):
            if x: o['care'].add(x)
        s=svc(r,'SET').lower()
        if 'residential' in s: o['setting'].add('Residential')
        if 'outpatient' in s: o['setting'].add('Outpatient')
        if 'detox' in s: o['setting'].add('Detox')
        if 'hospital inpatient' in s: o['setting'].add('Inpatient')
        if svc(r,'HOSP') or re.search(r'hospital|medical center|VAMC|CBOC|\bVA\b|regional medical',r['name1'],re.I): o['hosp']=True
out=[]
for key,o in orgs.items():
    st=o['state']; u=ucc.get(st,{}).get(o['name'])
    rec={k:o[k] for k in ('id','state','name','sites','own')}
    rec['care']=sorted(o['care']); rec['setting']=sorted(o['setting'])
    own=o['own']
    rec['ownType']='For-profit' if 'for-profit' in own else 'Nonprofit' if 'non-profit' in own else 'Government'
    rec['target']= rec['ownType']=='For-profit' and not o['hosp']
    rec['hospital']=o['hosp']
    if u is None:
        rec['ucc']='not_searched'; rec['filings']=[]; rec['signal']='Not searched yet'
    else:
        fs=[]; seen=set()
        for f in u['filings']:
            k=(f['file_no'],f['secured'])
            if f['file_no'] in seen: continue
            seen.add(f['file_no'])
            d=dt(f['filed']); l=dt(f['lapse'])
            fs.append({'debtor':f['debtor'],'no':f['file_no'],'filed':d.strftime('%Y-%m-%d') if d else '','lapse':l.strftime('%Y-%m-%d') if l else '','secured':f['secured'],'type':classify(f['secured']),'exact': len(norm(re.sub(r'\(.*?\)','',o['name'])).split())>=2 and norm(f['debtor']).startswith(norm(re.sub(r'\(.*?\)','',o['name']))) ,'active': bool(l and l>TODAY),'fid':f['fid']})
        fs.sort(key=lambda x:x['filed'],reverse=True)
        rec['ucc']='searched'; rec['searchTerm']=u['term'] or (u['tried'][0] if u['tried'] else ''); rec['filings']=fs
        recent=lambda f: f['filed'] and (TODAY-datetime.datetime.strptime(f['filed'],'%Y-%m-%d')).days<=730
        mca=[f for f in fs if f['type']=='mca']; mca_r=[f for f in mca if recent(f)]
        ag_r=[f for f in fs if f['type']=='agent' and recent(f)]
        lenders={re.sub(r'[^A-Z]','',f['secured'].upper())[:12] for f in mca if f['active']}
        if len(mca_r)>=2 or len(lenders)>=2: sig='Hot'
        elif any(f['active'] for f in mca) or ag_r: sig='Warm'
        elif fs: sig='Cool'
        else: sig='None found'
        rec['signal']=sig
        rec['mcaCount']=len(mca); rec['mcaRecent']=len(mca_r); rec['lastFiling']=fs[0]['filed'] if fs else ''
    out.append(rec)
json.dump(out,open('site/data.json','w'),separators=(',',':'))
c=collections.Counter((r['state'],r['signal']) for r in out); print(sorted(c.items()))
print(collections.Counter((r['state'],r['target']) for r in out))
for r in sorted([r for r in out if r['signal'] in('Hot','Warm')],key=lambda r:(r['signal'],-r.get('mcaCount',0))):
    print(r['signal'],r['ownType'],r['name'],'|',r['mcaCount'],r['mcaRecent'],'|',[ (f['filed'],f['secured'][:40],f['debtor'][:35]) for f in r['filings'] if f['type'] in('mca','agent')][:6])
