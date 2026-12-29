"""Runs the frozen refraction measurement on every star list. Year only from the file name (never DATE_O). Writes refr.jsonl; restartable."""
import sys,os,json,glob,time,re; sys.path.insert(0,'D:/hunter_scratch/goal_misdated_images/run6/code'); import numpy as np, refr, hclock as K
O='D:/hunter_scratch/goal_misdated_images/run6/china/refr.jsonl'; done=set()
if os.path.exists(O): done={json.loads(l)['name'] for l in open(O,encoding='utf8')}
idle=0; out=open(O,'a',encoding='utf8')
def year(n):
    y=re.match(r'^..(\d\d)',n); y=int(y[1]) if y else 60; return 1900+y+.5
while idle<90:
    L=[f for f in glob.glob(refr.S+'*.npz') if os.path.basename(f)[:-4] not in done and time.time()-os.path.getmtime(f)>3]
    if not L: idle+=1; time.sleep(10); continue
    idle=0
    for f in L:
        n=os.path.basename(f)[:-4]; d=dict(name=n)
        try:
            r=refr.measure(np.load(f),year(n))
            if r: d.update(r); c=n[:2]; d['blind']=K.blind(c,r) if c in K.LAT else None
        except Exception as e: d['fail']=repr(e)[:150]
        out.write(json.dumps(d,default=float)+'\n'); done.add(n)
    out.flush()
print('end',len(done))
