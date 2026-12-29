"""Pack the finished image tests for the bundle: sources without a star, predicted places of the asteroids, and the result of a replay from exactly these packed numbers. usage: pack.py"""
import sys,os,json,hashlib,csv,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import runcn as R,imgclock as C; from ephem import A,eph
from go2 import jd
E=None; O=H+'/../../final/data/image_test'; os.makedirs(O,exist_ok=True); S={x['plate']:x for f in ('sample.json','target.json') for x in reversed(json.load(open(H+'/../'+f)))}; RES={}
for l in open(H+'/../results2.jsonl'): j=json.loads(l); RES[j['plate']]=j
for n,x in S.items():
    if n not in RES or 'error' in RES[n] or RES[n].get('rms',99)>3: continue
    if os.path.exists(f'{O}/{n}.npz'): continue
    if E is None: E=eph()
    z=np.load(f'{R.F}/{n}_src.npz'); rec=jd(x); lon,lat=R.SITE[n[:2]]; j0,j1=R.window(n,rec,1.05); j0,j1=max(j0,E.ep[0]+30),min(j1,E.ep[-1]-30)
    ms,K,X,v,I=C.predict(E,A,float(z['ra0']),float(z['de0']),z['half'],lon,lat,j0,j1,C.CONF[x['tel']]['vlim']+1.); D=C.detections(z,x['tel']); dr=C.drift(z); seed=int(hashlib.sha256(n.encode()).hexdigest()[:8],16)
    names=np.array([str(E.name[i]).strip() for i in I]); np.savez_compressed(f'{O}/{n}.npz',ms=ms,K=K.astype('i4'),X=X.astype('f4'),v=v.astype('f4'),names=names.astype('U28'),D=D.astype('f4'),half=z['half'],drift=dr,seed=seed,tel=x['tel'],exposure=x['exp']*60.)
    print(n,len(D),'sources',os.path.getsize(f'{O}/{n}.npz'),flush=True)
