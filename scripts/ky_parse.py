import re, html
def parse(h):
    h=h.replace('\xa0',' ')
    out=[]; last_sp={}
    for tid, body in re.findall(r'(?s)<table id="[^"]*(searchlist\d)_Table1".*?>(.*?)</table>', h):
        for row in re.findall(r'(?s)<tr class="[^"]*bg"[^>]*>(.*?)</tr>', body):
            tds=re.findall(r'(?s)<td[^>]*>(.*?)</td>', row)
            cells=[re.sub(r'\s+',' ',html.unescape(re.sub(r'<br\s*/?>',' | ',re.sub(r'<(?!br)[^>]+>','',c)))).strip() for c in tds]
            m=re.search(r'filing=(\d+)', row)
            if len(cells)<4 or not m: continue
            fid=m.group(1)
            sp=cells[4] if len(cells)>4 else ''
            if sp: last_sp[fid]=sp
            out.append({'debtor':cells[0],'file_no':cells[1],'filed':cells[2],'lapse':cells[3],'secured':sp or last_sp.get(fid,''),'fid':fid,'match':'standard' if tid=='searchlist1' else 'nonstandard'})
    # second pass fill
    for o in out:
        if not o['secured']: o['secured']=last_sp.get(o['fid'],'')
    return out
