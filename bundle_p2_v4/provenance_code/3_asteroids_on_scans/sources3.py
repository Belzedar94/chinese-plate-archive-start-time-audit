"""As sources.py, but the first guess for the sky position of a pixel comes from the star list of the archive (pixel and Gaia position of up to 6,000 stars) instead of the header."""
import sys,os,json,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,'D:/hunter_scratch/goal_misdated_images/run6/code')
import sources as S; from scipy.spatial import cKDTree
ST='D:/hunter_scratch/goal_misdated_images/run6/china/stars/'
def starlist(n):
    if not os.path.exists(ST+n+'.npz'):
        import census; census.one(n)
    return np.load(ST+n+'.npz')
def main(scan,gaia,out,epoch,name):
    z=np.load(scan); I=z['I']; H=json.loads(str(z['H'])); b=int(z['b']); d=S.detect(I); ny,nx=I.shape; G=np.load(gaia); L=starlist(name)['pos']; r0,d0=float(H['CRVAL1']),float(H['CRVAL2'])
    P=S.tan(L[:,2],L[:,3],r0,d0)[0]; c=np.array([nx*b/2,ny*b/2]); u=(L[:,:2]-c)/c.max(); m=np.ones(len(u),bool)
    for _ in range(8): cf=np.linalg.lstsq(S.poly(u[m,0],u[m,1],3),P[m],rcond=None)[0]; e=np.hypot(*(P-S.poly(u[:,0],u[:,1],3)@cf).T); m=e<4*np.median(e[m])+.2
    first=float(np.median(e[m])); f=lambda x,y:(lambda w:S.poly(w[:,0],w[:,1],3)@cf)((np.stack([(x+.5)*b+.5,(y+.5)*b+.5],-1)-c)/c.max())
    mid=f(np.array([nx/2-.5]),np.array([ny/2-.5]))[0]; X=f(d[:,0],d[:,1]); ra,de=S.untan(X[:,0]/3600,X[:,1]/3600,r0,d0); r0,d0=map(float,S.untan(mid[0]/3600,mid[1]/3600,r0,d0)); X=S.tan(ra,de,r0,d0)[0]
    pm=np.nan_to_num(G[:,2:4]); st,cz=S.tan(G[:,0]+pm[:,0]*(epoch-2016)/3.6e6/np.cos(np.radians(G[:,1])),G[:,1]+pm[:,1]*(epoch-2016)/3.6e6,r0,d0); k=cz>.5; st,G=st[k],G[k]
    cx=np.array([[0.,nx-1.,0.],[0.,0.,ny-1.]]); s=f(cx[0],cx[1]); half=np.array([np.hypot(*(s[1]-s[0])),np.hypot(*(s[2]-s[0]))])/2; scale=float(2*half[0]/(nx-1)); Q=max(half)
    # half is used as the box along right ascension and declination; keep that order if the scan is turned
    if abs((s[1]-s[0])[1])>abs((s[1]-s[0])[0]): half=half[::-1]
    o=np.argsort(-d[:,6]); inb=(np.abs(st)<Q).all(1); g=np.sort(G[inb,4]); lim=g[min(len(g)-1,1500)]; sj=st[G[:,4]<lim+1.5]; T=cKDTree(sj); q=o[:4000]; tol=max(6.,4*scale); hist=[]
    for it in range(7):
        D,j=T.query(X[q],distance_upper_bound=tol); k=np.isfinite(D); od=1 if it<2 else 2 if it<3 else 3; A=S.poly(X[q][k,0]/Q,X[q][k,1]/Q,od); r=sj[j[k]]-X[q][k]; m=np.ones(len(r),bool)
        for _ in range(4): cf2=np.linalg.lstsq(A[m],r[m],rcond=None)[0]; e=np.hypot(*(r-A@cf2).T); m=e<3*np.median(e[m])+.3
        X=X+S.poly(X[:,0]/Q,X[:,1]/Q,od)@cf2; rms=float(np.sqrt(np.mean((r-A@cf2)[m]**2))); tol=max(2.5*scale,tol*.6,5*rms) if rms<3 else tol; hist.append((int(m.sum()),round(rms,2)))
    J=np.linalg.lstsq(np.c_[d[:,:2]-d[:,:2].mean(0),np.ones(len(d))],X,rcond=None)[0][:2]; v=np.stack([np.cos(d[:,4]),np.sin(d[:,4])],1)@J; ang=np.degrees(np.arctan2(v[:,1],v[:,0]))%180
    near,ig=cKDTree(st).query(X); np.savez_compressed(out,pix=d[:,:2],X=X.astype('f4'),a=(d[:,2]*scale).astype('f4'),b=(d[:,3]*scale).astype('f4'),ang=ang.astype('f4'),len=(d[:,8]*scale).astype('f4'),wid=(d[:,9]*scale).astype('f4'),npix=d[:,5].astype('i4'),flux=d[:,6].astype('f4'),pk=d[:,7].astype('f4'),near=near.astype('f4'),gmag=G[ig,4].astype('f4'),half=half,scale=scale,ra0=r0,de0=d0,rms=rms,nstar=hist[-1][0],H=json.dumps(H),J=J)
    print(name,'centre %.3f %.3f half %.2f x %.2f deg'%(r0,d0,*half/3600),'list fit %.2f'%first,'sources',len(X),'fit',hist[0],hist[-1],flush=True)
