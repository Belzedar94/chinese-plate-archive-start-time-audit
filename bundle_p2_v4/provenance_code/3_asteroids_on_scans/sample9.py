"""Draws of amendment 9. Order by sha256 of 'trail ' + plate name. Plates that were already used in the asteroid test are left out.
trail groups: scans of telescope 09 with at least four published places that fit the second exposure and none that equals START_O.
old groups: scans of telescopes 10 and 11 around the change, near the ecliptic, with at least 6 (telescope 10, smaller field: 3) expected asteroids, UT and Beijing time together, as in sample.py."""
import sys,json,hashlib,re; B='D:/hunter_scratch/goal_misdated_images/run6/'; sys.path[:0]=[B+'final/code',B+'image/code']; import numpy as np, table as T, published as Pu; from collections import defaultdict; from ephem import A,eph
P=T.plates(); Q={p['name']:p for p in P}; used={r['filename'] for r in T.read('results.csv','data/image_test')}|{r['filename'] for r in T.read('draw.csv','data/image_test')}; off=defaultdict(list); h=lambda n:hashlib.sha256(('trail '+n).encode()).hexdigest()
for r in Pu.load():
    p=Q[r['filename']]
    if p['j'] and p['h'] is not None and p['exp'] and r['speed'] and r['speed']>.25 and r['miss']<30: off[p['name']].append((r['jd']-p['j']-p['h']/24)*1440)
def tr(lo,hi,d): return sorted((n for n,v in off.items() if n not in used and Q[n]['tel']=='09' and lo<=Q[n]['exp']<=hi and sum(abs(q-Q[n]['exp']/2-d)<.6 for q in v)>=4 and all(abs(q)>.6 for q in v)),key=h)
out=dict(short=tr(0,45,25)[:8],long=tr(45.01,999,-5)[:5]); E=eph(); I=np.arange(len(E.name)); e0=np.radians(23.4393); site=(118.821,32.067)
def lat(p): a,d=np.radians(p['ra']),np.radians(p['de']); return np.degrees(np.arcsin(np.sin(d)*np.cos(e0)-np.cos(d)*np.sin(e0)*np.sin(a)))
def few(p):
    n=0
    for c in (0.,8.):
        u,V=A.predict(E,I,np.full(len(I),p['j']+(p['h']-c)/24+p['exp']/2880),*site); q=A.tan(u,p['ra'],p['de']); n+=int((((u@A.unit(p['ra'],p['de']))>.9)&(np.abs(q)<p['half']*3600).all(1)&(V<14.5)).sum())
    return n
for g,f in dict(N_before=lambda p:p['series']=='N' and '1954-06'<p['date'] and T.middle_series(p)=='start',N_after=lambda p:p['series']=='N' and T.middle_series(p)=='middle',T_before=lambda p:p['series']=='T' and '1954-06'<p['date']<='1957-01-06').items():
    L=[p for p in P if p['site']=='ZT' and p['j'] and p['h'] is not None and p['ra'] is not None and p['exp'] and p['exp']>=20 and f(p) and p['name'] not in used and abs(lat(p))<8]; L.sort(key=lambda p:h(p['name'])); out[g]=[]; print(g,len(L))
    for p in L:
        if few(p)>=(6 if g[0]=='T' else 3): out[g].append(p['name'])
        if len(out[g])>=5: break
json.dump(out,open(B+'image/draw9.json','w'),indent=1)
for g,v in out.items(): print(g,[(n,Q[n]['plate'],Q[n]['date'],Q[n]['exp']) for n in v])
