import re, sys, html, http.cookiejar, urllib.request, urllib.parse
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def get(u,data=None):
    r=op.open(urllib.request.Request(u,data=data,headers={'User-Agent':'Mozilla/5.0'}),timeout=40); return r.geturl(), r.read().decode('utf-8','replace')
def search(name):
    url,h=get('https://web.sos.ky.gov/ftucc/search.aspx')
    f={m.group(1):html.unescape(m.group(2)) for m in re.finditer(r'name="(__[A-Z]+)"[^>]*value="([^"]*)"',h)}
    f['ctl00$ContentPlaceHolder1$SearchForm1$tOrgname']=name
    f['ctl00$ContentPlaceHolder1$SearchForm1$bSearch']='Search'
    return get(url, urllib.parse.urlencode(f).encode())
if __name__=='__main__':
    u,h=search(sys.argv[1]); open('raw/ky_result.html','w').write(h); print(u)
    print(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' | ',re.sub(r'(?s)<(script|style).*?</\1>','',h)))[:4000])
