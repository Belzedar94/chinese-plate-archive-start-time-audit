"""Image clock for the Chinese plates. usage: runcn.py PLATE TEL [dev]. The recorded date only sets the middle of a window of +-1.05 years, moved by a random amount."""
import sys,os,json,time,hashlib,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import gaia,sources as S,imgclock as C; from ephem import A,eph
C.CONF.update({'BJ03':dict(sig=3.0,vlim=16.3,pk=4.2,wide=.6),'BJ04':dict(sig=3.5,vlim=16.3,pk=4.2,wide=.6),'ZT09':dict(sig=3.0,vlim=15.5,pk=4.2,wide=.6),'ZT10':dict(sig=3.0,vlim=15.0,pk=4.2,wide=.6),'ZT11':dict(sig=3.5,vlim=15.0,pk=4.2,wide=.6),'SH01':dict(sig=2.0,vlim=15.0,pk=4.2,wide=.6)})
GL={'BJ03':18.2,'BJ04':18.0,'ZT09':17.5,'ZT10':17.5,'ZT11':17.0,'SH01':17.0}
SITE={'SH':(121.187,31.096),'BJ':(117.577,40.396),'ZT':(118.821,32.067),'YN':(102.788,25.025),'QD':(120.32,36.07)}; F=os.path.join(H,'..','run')
def prep(n,tel):
    p=lambda e:f'{F}/{n}{e}'
    if os.path.exists(p('_src.npz')): return
    z=np.load(p('.npz')); K=json.loads(str(z['H'])); I=z['I']; q=np.percentile(I[::7,::7],[1,50,99]); 
    if q[1]-q[0]>1.5*(q[2]-q[1]): I=q[2]+q[0]-I; print('negative turned')
    np.savez(p('.tmp.npz'),I=I.astype('f4'),H=z['H'],b=z['b'],y0=0)
    if not os.path.exists(p('_gaia.npy')):
        nx,ny=K['NAXIS1'],K['NAXIS2']; s=np.hypot(K['CD1_1'],K['CD2_1']); g=gaia.field(K['CRVAL1'],K['CRVAL2'],nx*s+.1,ny*s+.1,GL[tel]); np.save(p('_gaia.npy'),g); print(len(g),'stars',flush=True)
    S.main(p('.tmp.npz'),p('_gaia.npy'),p('_src.npz'),1900+int(n[2:4])+.5); os.remove(p('.tmp.npz'))
def window(plate,rec,years):
    r=np.random.default_rng(int(hashlib.sha256(('window '+plate).encode()).hexdigest()[:12],16)); c=rec+r.uniform(-100,100); return c-365.25*years,c+365.25*years
def one(E,n,tel,rec_mid,exp_min,years=1.05):
    """rec_mid: JD of the middle if START_O were UT. only sets the window"""
    z=np.load(f'{F}/{n}_src.npz'); lon,lat=SITE[n[:2]]; j0,j1=window(n,rec_mid,years); j0,j1=max(j0,E.ep[0]+30),min(j1,E.ep[-1]-30); t0=time.time(); half=z['half']
    ms,K,X,v,I=C.predict(E,A,float(z['ra0']),float(z['de0']),half,lon,lat,j0,j1,C.CONF[tel]['vlim']+1.); D=C.detections(z,tel); dr=C.drift(z); P=C.Plate(ms,K,X,v,tel,exp_min*60,half,I); seed=int(hashlib.sha256(n.encode()).hexdigest()[:8],16); r=C.run(P,D,dr,seed)
    r['hits']=[(str(E.name[I[m]]).strip(),round(a,1),round(b,1),round(c,1)) for m,a,b,c in r['hits']]; r.update(plate=n,drift=[round(float(q),1) for q in dr],nights=len(ms),predicted=len(K),stars=int(z['nstar']),rms=float(z['rms']),centre=[float(z['ra0']),float(z['de0'])],seconds=round(time.time()-t0))
    d={}
    for w,t in (('UT',rec_mid),('BT',rec_mid-8/24)):
        l,tt,h=C.around(P,C.detections(z,tel),dr,t); q=[C.around(P,d2,dr,t)[0] for d2 in C.broken(D,P.half,seed)]; r['direct_'+w]=dict(lnl=round(l,2),minutes=round((tt-t)*1440,1),scrambled_max=round(max(q),2),hits=[(str(E.name[I[m]]).strip(),round(a,1),round(b,1),round(c,1)) for m,a,b,c in h if c>1])
    return r
