"""PROTOCOL_5: choose the stars from the records, fetch their light curves from the photometric release"""
import sys,os,json,urllib.request,time; sys.path.insert(0,'final/code'); import table as T,numpy as np; from concurrent.futures import ThreadPoolExecutor
L=[l.rstrip('\n').split('\t') for l in open('rr/gaia_rrab.tsv',encoding='utf8') if not l.startswith('#') and l.strip()]; h=[x.strip() for x in L[0]]; G=[dict(zip(h,[x.strip() for x in l])) for l in L[3:]]
f=lambda k: np.array([float(r[k]) for r in G]); ra,de,mag,e,P0=f('RA_ICRS'),f('DE_ICRS'),f('Gmagavg'),f('e_PF'),f('PF'); ok=(mag<14.8)&(11500/P0*e*24<3)&(de>-40)
spec={'BJ8603SD%d001'%k for k in [*range(2735,2741),*range(2774,2785),2800]}; n={'BJ':np.zeros(len(G),int),'ZT':np.zeros(len(G),int)}
for p in T.plates():
    if not(p['j'] and p['h'] is not None and p['ra'] is not None and p['exp'] and p['exp']<=65) or p['label'] or p['name'] in spec: continue
    if p['site']=='ZT' and T.middle_series(p)!='middle' or p['site'] not in n: continue
    n[p['site']]+=(abs(de-p['de'])<p['half']*.95)&(abs((ra-p['ra']+180)%360-180)*np.cos(np.radians(de))<p['half']*.95)
k=np.flatnonzero(ok&((n['BJ']>=6)|(n['ZT']>=6))); print(len(k),'stars; Xinglong',int((n['BJ'][k]>=6).sum()),'Purple Mountain',int((n['ZT'][k]>=6).sum()),flush=True); os.makedirs('rr/lc',exist_ok=True); json.dump([dict(G[i],nBJ=int(n['BJ'][i]),nZT=int(n['ZT'][i])) for i in k],open('rr/stars.json','w'),indent=0)
def get(i):
    s=G[i]['Source']; o=f'rr/lc/{s}'
    if os.path.exists(o) or os.path.exists(o+'.none'): return 0
    for t in range(4):
        try:
            b=urllib.request.urlopen(urllib.request.Request('https://casdc.china-vo.org/archive/CAP-PhotometricCatalogs/vars/'+s+'.fits',headers={'user-agent':'generic-client/1.0'}),timeout=60).read()
            if b[:6]==b'SIMPLE': open(o,'wb').write(b); return 1
        except urllib.error.HTTPError as x:
            if x.code==404: open(o+'.none','w').write('404'); return 0
        except Exception: pass
        time.sleep(3)
    return -1
with ThreadPoolExecutor(6) as p: R=list(p.map(get,k)); print('got',R.count(1),'missing',R.count(0),'failed',R.count(-1))
