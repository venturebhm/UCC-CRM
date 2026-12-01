import json, sys, time, urllib.request
states = {"KY":36, "IN":33, "OH":7}
centers = {"KY":"37.8,-85.7","IN":"39.8,-86.2","OH":"40.2,-82.8"}
for st, sid in states.items():
    rows=[]; page=1
    while True:
        url=f"https://findtreatment.gov/locator/exportsAsJson/v2?sAddr=%22{centers[st]}%22&limitType=0&limitValue={sid}&sType=both&pageSize=1000&page={page}"
        d=json.load(urllib.request.urlopen(url, timeout=60))
        rows+=d.get("rows",[])
        print(st, page, d.get("totalPages"), d.get("recordCount"), len(rows), flush=True)
        if page>=d.get("totalPages",0): break
        page+=1; time.sleep(0.5)
    json.dump(rows, open(f"raw/{st}.json","w"))
