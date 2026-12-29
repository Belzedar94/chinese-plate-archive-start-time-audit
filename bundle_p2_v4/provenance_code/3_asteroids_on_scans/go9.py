"""Scans of amendment 9 as they come in: sources, star match, then lines (telescope 09) or minute test (10 and 11)."""
import sys,os,json,time,hashlib,traceback; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); B='D:/hunter_scratch/goal_misdated_images/run6/'
import numpy as np, runcn as R, imgclock as C; from go2 import prep; from ephem import A,eph; sys.path.insert(0,B+'final/code'); import importlib.util
spec=importlib.util.spec_from_file_location('table9',B+'final/code/table.py'); 
import table as T
E=eph(); P={p['name']:p for p in T.plates()}; d=json.load(open(B+'image/draw9.json')); O=B+'final/data/minute_test'; os.makedirs(O,exist_ok=True); W=[n for v in d.values() for n in v]; done=set(); idle=0
while idle<500:
    did=False
    for n in W:
        if n in done or not os.path.exists(f'{R.F}/{n}.npz'): continue
        done.add(n); did=True; p=P[n]; tel='ZT'+p['tel']
        try:
            prep(n,tel); z=np.load(f'{R.F}/{n}_src.npz'); print(n,p['plate'],'rms %.2f'%z['rms'],'stars',int(z['nstar']),'sources',len(z['X']),flush=True)
            if tel!='ZT09':
                rec=p['j']+p['h']/24; lon,lat=R.SITE['ZT']; ms,K,X,v,I=C.predict(E,A,float(z['ra0']),float(z['de0']),z['half'],lon,lat,rec-1.,rec+1.,C.CONF[tel]['vlim']+1.); k=int(np.argmin(abs(ms-rec))); m=K==k
                D=C.detections(z,tel); np.savez_compressed(f'{O}/{n}.npz',ms=ms[k:k+1],K=np.zeros(int(m.sum()),'i4'),X=X[:,m].astype('f4'),v=v[m].astype('f4'),names=np.array([str(E.name[i]).strip() for i in I[m]]).astype('U28'),D=D.astype('f4'),half=z['half'],drift=C.drift(z),seed=int(hashlib.sha256(n.encode()).hexdigest()[:8],16),tel=tel,exposure=p['exp']*60.); print('   packed',int(m.sum()),'asteroids',len(D),'sources',flush=True)
            os.remove(f'{R.F}/{n}.npz')
        except Exception as e: traceback.print_exc(); print(n,'FAILED',repr(e)[:150],flush=True)
        break
    if not did: idle+=1; time.sleep(15)
