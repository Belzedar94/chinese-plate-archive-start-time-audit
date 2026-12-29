"""Strips of pixels along the paths of known asteroids. usage: strips.py OUT.npz SCAN.npz ...
Every strip runs along the motion of one asteroid through its published place: 1 arcsec steps, 71 lines across (-35 to +35), from 80 minutes before to 110 minutes after START_O.
Values as in the scan, averaged 3 x 3, light always positive."""
import sys,os,json,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); B='D:/hunter_scratch/goal_misdated_images/run6/'; sys.path[:0]=[B+'final/code',H]
from scipy.ndimage import map_coordinates; from scipy.spatial import cKDTree
import runcn as R,gaia2,sources3,table as T,published as Pu
P={p['name']:p for p in T.plates()}; out={}
for f in sys.argv[2:]:
    n=os.path.basename(f)[:-4].replace('keep_',''); p=P[n]; z=np.load(f); K=json.loads(str(z['H'])); I=z['I'].astype('f4'); q=np.percentile(I[::7,::7],[1,50,99]); neg=bool(q[1]-q[0]>1.5*(q[2]-q[1])); g=B+f'look/{n}_gaia.npy'
    J=q[2]+q[0]-I; done=[]
    # light and dark: the first guess comes from the histogram and fails on some scans. If fewer than 300 stars match, the other sign is tried and the one with more stars is kept
    if not os.path.exists(g):
        s=np.hypot(K['CD1_1'],K['CD2_1']); a=(K['CRVAL1'],K['CRVAL2'],K['NAXIS1']*s+.2,K['NAXIS2']*s+.2,R.GL['ZT'+p['tel']]); np.save(g,gaia2.field(*a))
    for sign in (neg,not neg):
        t=B+f'look/{n}.tmp.npz'; c=B+f'look/{n}_src3_{int(sign)}.npz'; np.savez(t,I=J if sign else I,H=z['H'],b=z['b'],y0=0)
        try: sources3.main(t,g,c,1900+int(n[2:4])+.5,n); done.append((int(np.load(c)['nstar']),sign,c))
        except Exception as e: print('   ',repr(e)[:90])
        os.remove(t)
        if done and max(done)[0]>=300: break
    m_,neg,o=max(done); I=J if neg else I
    s=np.load(o); print(n,p['plate'],'negative' if neg else '','rms',float(s['rms']),'stars',int(s['nstar']),flush=True)
    if not (float(s['rms'])<2 and int(s['nstar'])>=300): print('   no star match'); continue
    X=s['X'].astype('f8'); tree=cKDTree(X); a0,d0=np.radians(float(s['ra0'])),np.radians(float(s['de0'])); k=0
    for r in sorted((r for r in Pu.load() if r['filename']==n and r['speed'] and r['speed']>.25 and r['miss']<30),key=lambda r:r['mpc_record']):
        a,d=np.radians(r['ra']),np.radians(r['de']); c=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(a-a0); xy=np.array([np.cos(d)*np.sin(a-a0)/c,(np.cos(d0)*np.sin(d)-np.sin(d0)*np.cos(d)*np.cos(a-a0))/c])*206264.806
        g_=np.arctan2(np.sin(d0)*np.sin(a-a0),np.cos(a-a0)); v=np.array([float(r['orbit_motion_east_arcsec_per_min']),float(r['orbit_motion_north_arcsec_per_min'])]); v=np.array([v[0]*np.cos(g_)-v[1]*np.sin(g_),v[0]*np.sin(g_)+v[1]*np.cos(g_)]); w=np.hypot(*v); e=v/w; m=np.array([-e[1],e[0]])
        t0=(r['jd']-p['j']-p['h']/24)*1440; u=np.arange(np.floor((-80-t0)*w),np.ceil((110-t0)*w)+1); y=np.arange(-35,36)
        j=tree.query(xy,60)[1]; A=np.c_[X[j]-xy,np.ones(len(j))]; M=np.linalg.lstsq(A,s['pix'][j],rcond=None)[0]; res=np.abs(s['pix'][j]-A@M); keep=res.max(1)<3*np.median(res.max(1))+.2; M=np.linalg.lstsq(A[keep],s['pix'][j][keep],rcond=None)[0]
        G=(u[None,:,None]*e+y[:,None,None]*m); C=G@M[:2]+M[2]; S=map_coordinates(I,[C[...,1],C[...,0]],order=1,mode='constant',cval=np.nan)
        if not np.isfinite(S).all(): continue
        out[f'{n}|{k}|pixels']=np.round(S).astype('i2'); out[f'{n}|{k}|along']=np.array([u[0],w,t0]); out[f'{n}|{k}|record']=np.array(r['mpc_record']); k+=1
    print('   strips',k,flush=True)
np.savez_compressed(sys.argv[1],**out)
