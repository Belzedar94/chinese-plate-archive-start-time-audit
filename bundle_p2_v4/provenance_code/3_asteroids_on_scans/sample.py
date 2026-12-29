"""Draw of the image sample, PROTOCOL_2 part F. Order by sha256 of the plate name. Uses the number of bright asteroids under UT and under Beijing time together, never which one fits."""
import sys,json,hashlib,io,contextlib,re; sys.path.insert(0,'D:/hunter_scratch/goal_misdated_images/run6/image/code'); sys.path.insert(0,'D:/hunter_scratch/goal_misdated_images/run6/code'); import numpy as np
with contextlib.redirect_stdout(io.StringIO()): exec(open('D:/hunter_scratch/goal_misdated_images/run6/code/ch_clock.py').read())
from ephem import A,eph
E=eph(); e0=np.radians(23.4393)
def ex(r):
    m=re.match(r'^([\d.]+)\s*m+(?:([\d.]+)s)?',r['exp_o']); return float(m[1])+(float(m[2])/60 if m[2] else 0) if m else 0.
def elat(ra,de): a,d=np.radians(ra),np.radians(de); return np.degrees(np.arcsin(np.sin(d)*np.cos(e0)-np.cos(d)*np.sin(e0)*np.sin(a)))
LIM={'BJ03':15.5,'BJ04':15.5,'SH01':14.0,'ZT09':15.0,'ZT10':14.5,'ZT11':14.5}; WANT={'BJ03':10,'BJ04':7,'SH01':8,'ZT':6}; out={g:[] for g in WANT}; I=np.arange(len(E.name))
R=[x for x in rows if x[1]+x[2] in LIM and abs(elat(x[6],x[7]))<8 and 10<=ex(x[0])<=90 and x[3]>2435200]; R.sort(key=lambda x:hashlib.sha256(x[0]['filename'].encode()).hexdigest()); print(Counter(x[1]+x[2] for x in R))
for x in R:
    k=x[1]+x[2]; g='ZT' if x[1]=='ZT' else k
    if len(out[g])>=WANT[g]+6: continue
    r=x[0]; h=float(r['naxis1'])/2*np.hypot(float(r['cd1_1']),float(r['cd2_1']))*3600; n=[]
    for c in ('UT','BT civil'):
        t=hyp[c](x[3],x[4],x[1])+ex(r)/2/1440; u,V=A.predict(E,I,np.full(len(I),t),*site[x[1]]); q=A.tan(u,x[6],x[7]); n.append(int((((u@A.unit(x[6],x[7]))>.9)&(np.abs(q)<h).all(1)&(V<LIM[k])).sum()))
    if sum(n)>=6: out[g].append(dict(plate=r['filename'],group=g,tel=k,date=r['date_o'],start=r['start_o'],exp=ex(r),both=sum(n),object=r['object'],rank=len(out[g]),wanted=WANT[g]))
json.dump([y for v in out.values() for y in v],open('D:/hunter_scratch/goal_misdated_images/run6/image/sample.json','w'),indent=0)
for g,v in out.items():
    print(g)
    for y in v: print('  ',y['rank'],y['plate'],y['object'][:16],y['date'],y['start'],y['exp'],'expected under both together',y['both'])
