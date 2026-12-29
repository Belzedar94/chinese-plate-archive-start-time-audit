"""Loop over the drawn plates (sample.json, then target.json). As go.py, with the new star match and the new star service. Failed plates keep their scan."""
import sys,json,os,time,traceback; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import runcn as R, sources2, gaia2, numpy as np, datetime as dt
from ephem import eph; E=eph() if __name__=="__main__" else None; F=R.F; O=H+'/../results2.jsonl'; done={json.loads(l)['plate'] for l in open(O)} if os.path.exists(O) else set(); idle=0
def prep(n,tel):
    p=lambda e:f'{F}/{n}{e}'
    z=np.load(p('.npz')); K=json.loads(str(z['H'])); I=z['I']; q=np.percentile(I[::7,::7],[1,50,99]); neg=q[1]-q[0]>1.5*(q[2]-q[1])
    if neg: I=q[2]+q[0]-I; print('negative turned')
    np.savez(p('.tmp.npz'),I=I.astype('f4'),H=z['H'],b=z['b'],y0=0)
    if not os.path.exists(p('_gaia.npy')):
        nx,ny=K['NAXIS1'],K['NAXIS2']; s=np.hypot(K['CD1_1'],K['CD2_1']); a=(K['CRVAL1'],K['CRVAL2'],nx*s+.2,ny*s+.2,R.GL[tel]); g=gaia2.field(*a); np.save(p('_gaia.npy'),g); json.dump(dict(zip(('ra','de','w','h','g'),a)),open(p('_gaia.json'),'w'))
    sources2.main(p('.tmp.npz'),p('_gaia.npy'),p('_src.npz'),1900+int(n[2:4])+.5,n); os.remove(p('.tmp.npz'))
def jd(x): h=[float(q) for q in x['start'].split(':')]; return dt.date.fromisoformat(x['date']).toordinal()+1721424.5+(h[0]+h[1]/60+h[2]/3600)/24+x['exp']/2880
while __name__=="__main__" and idle<700:
    S=[x for f in ('sample.json','target.json') if os.path.exists(H+'/../'+f) for x in json.load(open(H+'/../'+f)) if x['rank']<x['wanted']]; did=False
    if all(x['plate'] in done for x in S): break
    for x in S:
        n=x['plate']
        if n in done or not os.path.exists(f'{F}/{n}.npz'): continue
        did=True; done.add(n)
        try: prep(n,x['tel']); r=R.one(E,n,x['tel'],jd(x),x['exp'])
        except Exception as e: r=dict(plate=n,error=repr(e)[:200],reported=False); traceback.print_exc()
        r.update(group=x['group'],start=x['start'],date=x['date'],exp=x['exp']); open(O,'a').write(json.dumps(r,default=float)+'\n')
        if 'error' in r: print(n,r['error'],flush=True)
        else: print(n,x['group'],'stars',r['stars'],'rms %.2f'%r['rms'],'ndet',r['ndet'],'lnl %.1f second %.1f null %.1f match %d %s'%(r['lnl'],r['second'],r['nullmax'],r['nmatch'],'REPORTED' if r['reported'] else '-'),'| best minus recorded read as BT %.3f d = %+.1f min'%(r['t']-jd(x)+8/24,(r['t']-jd(x)+8/24)*1440),'| as UT %+.1f min'%((r['t']-jd(x))*1440),'| direct UT',{k:v for k,v in r['direct_UT'].items() if k!='hits'},'BT',{k:v for k,v in r['direct_BT'].items() if k!='hits'},r['seconds'],'s',flush=True); os.remove(f'{F}/{n}.npz') if r['rms']<3 and x['group'] not in ('KEEP',) else None
        break
    if not did: idle+=1; time.sleep(15)
