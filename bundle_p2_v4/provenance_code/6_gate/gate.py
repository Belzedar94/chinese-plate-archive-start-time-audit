"""Live gate: what is public about wrong times in the Chinese plate archive? Pages -> receipts/pages.csv, API searches -> receipts/searches.csv (web searches are added by hand from web_searches.json)"""
import urllib.request,urllib.parse,hashlib,csv,json,re,time,os,sys,datetime as dt
B='D:/hunter_scratch/goal_misdated_images/run6/'; O=B+'gate3/'; os.makedirs(O,exist_ok=True)
W=re.compile(r'100742|103032|china[ -]?vo|nadc|legacyplate|chinese (plate|astronomical plate)|china astronomical plate|xinglong|purple mountain|zijinshan|sheshan|zo-?s[eè]|qingdao|START_O',re.I)
now=lambda:dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'); pages=[]; found=[]
def get(u,keep=True,lines=True):
    for k in range(4):
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'generic-client/1.0','Accept':'*/*'}),timeout=90); b=r.read(); break
        except Exception as e: err=e; time.sleep(4+6*k)
    else: print('NO ANSWER',u,repr(err)[:100]); return None
    s=b.decode('utf8','replace'); L=[l for l in s.split('\n') if W.search(l)]
    if keep:
        pages.append([u,now(),len(b),hashlib.sha256(b).hexdigest(),len(L)]); open(O+re.sub(r'\W+','_',u)[-90:],'wb').write(b)
        for l in L:
            m=W.search(l); found.append((u,l[max(0,m.start()-160):m.end()+240].strip()))
    return s
hunt=get('https://skydex.org/hunts.txt?id=misdated-historical-images'); get('https://skydex.org/hunts/misdated-historical-images'); ll=get('https://skydex.org/llms.txt')
ids=sorted(set(re.findall(r'skydex\.org/([a-z0-9-]+)\.md',hunt or ''))|set(re.findall(r'/entries/([a-z0-9-]+)',hunt or ''))); print('entries named by the hunt page:',ids)
for i in ids: get(f'https://skydex.org/{i}.md')
for u in ('https://api.github.com/repos/macrogrants/skydex/commits/main','https://api.github.com/repos/macrogrants/skydex/pulls?state=open&per_page=100','https://api.github.com/repos/macrogrants/skydex/pulls?state=all&sort=created&direction=desc&per_page=100','https://api.github.com/repos/macrogrants/skydex/pulls?state=all&sort=created&direction=desc&per_page=100&page=2','https://api.github.com/repos/profjsb/blinddate/commits/main','https://raw.githubusercontent.com/profjsb/blinddate/main/README.md','https://api.github.com/repos/profjsb/blinddate/git/trees/main?recursive=1'): get(u)
S=[]
def search(where,u,words,count,texts):
    s=get(u,keep=False)
    if s is None: S.append([where,words,now(),0,0,'no answer']); return
    t=texts(s); hit=[x for x in t if W.search(x)]; S.append([where,words,now(),len(t),0,count(s)+', '+str(len(hit))+' name one of the observatories or this archive'])
    for h in hit: found.append((where+': '+words,h[:300]))
q=urllib.parse.quote
for w in ('"China Astronomical Plates"','Chinese astronomical plates time','Purple Mountain Observatory plates universal time start middle exposure','Xinglong Schmidt plates Beijing time','10.12149/100742','10.12149/103032','digitized plates wrong start time Beijing time'):
    search('Zenodo',f'https://zenodo.org/api/records?q={q(w)}&size=25&sort=bestmatch',w,lambda s:str(json.loads(s)['hits']['total'])+' hits in all',lambda s:[(h['metadata'].get('title','')+' | '+re.sub('<[^>]+>','',h['metadata'].get('description','')))[:3000] for h in json.loads(s)['hits']['hits']])
    search('DataCite',f'https://api.datacite.org/dois?query={q(w)}&page[size]=25',w,lambda s:str(json.loads(s)['meta']['total'])+' hits in all',lambda s:[str(d['attributes'].get('titles'))+' | '+str(d['attributes'].get('descriptions'))[:3000] for d in json.loads(s)['data']])
for w in ('all:"astronomical plates" AND all:China','all:"photographic plates" AND all:"Beijing time"','all:"photographic plates" AND all:Xinglong','all:"photographic plates" AND all:"Purple Mountain"'):
    search('arXiv',f'https://export.arxiv.org/api/query?search_query={q(w)}&max_results=50&sortBy=submittedDate',w,lambda s:(re.findall(r'<opensearch:totalResults[^>]*>(\d+)',s) or ['?'])[0]+' hits in all',lambda s:[re.sub(r'\s+',' ',x) for x in re.findall(r'<entry>(.*?)</entry>',s,re.S)]); time.sleep(3)
for w in ('china astronomical plates','legacyplate','chinese plate archive','xinglong plates','blinddate','misdated plates'):
    search('GitHub repositories',f'https://api.github.com/search/repositories?q={q(w)}&per_page=50&sort=updated',w,lambda s:str(json.loads(s)['total_count'])+' hits in all',lambda s:[r['full_name']+' | '+str(r['description'])+' | '+r['updated_at'] for r in json.loads(s)['items']]); time.sleep(7)
csv.writer(open(O+'pages.csv','w',newline='',encoding='utf8'),lineterminator='\n').writerows([['address','fetched_utc','bytes','sha256','lines_on_this_archive'],*pages])
json.dump(S,open(O+'searches.json','w'),indent=1); json.dump(found,open(O+'found.json','w',encoding='utf8'),indent=1,ensure_ascii=False)
for p in pages: print(p[0][:110],p[2],p[4])
for s in S: print(s)
print(len(found),'lines to read')
