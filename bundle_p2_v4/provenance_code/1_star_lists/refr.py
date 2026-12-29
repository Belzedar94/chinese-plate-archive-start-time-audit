"""Refraction clock: hour angle of a plate from the squeeze of the field along the vertical. Input: compact star list of one plate. The recorded date and time are not read."""
import numpy as np
S='D:/hunter_scratch/goal_misdated_images/run6/china/stars/'
def tanp(ra,de,ra0,de0):
    ra,de,ra0,de0=map(np.radians,(ra,de,ra0,de0)); c=np.sin(de0)*np.sin(de)+np.cos(de0)*np.cos(de)*np.cos(ra-ra0)
    return np.cos(de)*np.sin(ra-ra0)/c,(np.cos(de0)*np.sin(de)-np.sin(de0)*np.cos(de)*np.cos(ra-ra0))/c
def sky(px,py,cx,cy,ra,de):
    """ra, dec of the plate centre from the star list itself"""
    ra0,de0=np.degrees(np.arctan2(np.median(np.sin(np.radians(ra))),np.median(np.cos(np.radians(ra)))))%360,np.median(de)
    for _ in range(3):
        X,Y=tanp(ra,de,ra0,de0); u=(px-cx)/1e4; v=(py-cy)/1e4; D=np.stack([np.ones_like(u),u,v,u*u,u*v,v*v],1); w=np.ones(len(u),bool)
        for _ in range(4):
            a,*_=np.linalg.lstsq(D[w],X[w],rcond=None); b,*_=np.linalg.lstsq(D[w],Y[w],rcond=None); r=np.hypot(X-D@a,Y-D@b); w=r<5*np.median(r[w])
        de0,ra0=de0+np.degrees(b[0]),(ra0+np.degrees(a[0])/np.cos(np.radians(de0)))%360
    return ra0,de0
def jac(z,epoch,order=3):
    """symmetric distortion (e1,e2) of the map sky -> plate at the plate centre, frame: e1 = (north minus east)... see code; also colour vector"""
    pos,rest=z['pos'],z['rest'].astype('f8'); x,y,ra,de=pos.T; m,fl,fw,ar,el,pa,pd,G,R,B=rest.T
    ok=(np.abs(pa)<300)&(np.abs(pd)<300)&(B>0)&(R>0); x,y,ra,de,m,pa,pd,G,c=[q[ok] for q in (x,y,ra,de,m,pa,pd,G,B-R)]
    if len(x)<60: return None
    cx,cy=(x.max()+x.min())/2,(y.max()+y.min())/2; dt=epoch-2015.5; de1=de+pd*dt/3.6e6; ra1=ra+pa*dt/3.6e6/np.cos(np.radians(de))
    ra0,de0=sky(x,y,cx,cy,ra1,de1); X,Y=tanp(ra1,de1,ra0,de0); sc=np.percentile(np.hypot(X,Y),90); X/=sc; Y/=sc
    mm=(G-np.median(G)); cc=c-np.median(c); T=[X**i*Y**j for i in range(order+1) for j in range(order+1-i)]; names=[(i,j) for i in range(order+1) for j in range(order+1-i)]
    D=np.stack(T+[mm,mm*mm,mm*X,mm*Y,cc,cc*X,cc*Y],1); n,p=D.shape
    if n<p+20: return None
    # the scanner counts x to the right and y upwards; divide by the mean scale later
    w=np.ones(n,bool)
    bins=np.quantile(G,np.linspace(0,1,7)); k=np.clip(np.searchsorted(bins,G)-1,0,5); W=np.ones(n)
    for it in range(10):
        Dw=D[w]*W[w,None]; a,*_=np.linalg.lstsq(Dw,x[w]*W[w],rcond=None); b,*_=np.linalg.lstsq(Dw,y[w]*W[w],rcond=None); rx=x-D@a; ry=y-D@b
        s=np.array([1.4826*np.median(np.abs(np.r_[rx[w&(k==q)],ry[w&(k==q)]])) if (w&(k==q)).sum()>5 else np.nan for q in range(6)]); s=np.where(np.isfinite(s),s,np.nanmax(s)); s=np.maximum(s,.02); W=1/s[k]; nw=(np.abs(rx)<3.5*s[k])&(np.abs(ry)<3.5*s[k])
        if it>3 and (nw==w).all(): break
        w=nw
    Dw=D[w]*W[w,None]; C=np.linalg.inv(Dw.T@Dw); chi=((np.r_[rx[w],ry[w]]*np.r_[W[w],W[w]])**2).sum()/(2*w.sum()-2*p)
    i10,i01=names.index((1,0)),names.index((0,1)); J=np.array([[a[i10],a[i01]],[b[i10],b[i01]]])/sc     # pixel per radian, columns: east, north
    ic=len(T)+4; col=np.array([a[ic],b[ic]]); dc=np.sqrt(C[ic,ic]*chi); ej=np.sqrt(C[i10,i10]*chi)/sc
    # sky frame: M = J^T J / scale^2 = 1 + 2 e , e symmetric
    sg=np.sign(np.linalg.det(J)); scl=np.sqrt(abs(np.linalg.det(J))); M=J.T@J/scl**2
    e1=(M[0,0]-M[1,1])/4; e2=M[0,1]/2      # e = [[e1,e2],[e2,-e1]] in (east,north)
    # pixel frame: N = J J^T / scale^2, distortion as seen by the scanner
    N=J@J.T/scl**2; p1=(N[0,0]-N[1,1])/4; p2=N[0,1]/2
    q=np.linalg.inv(J)@col*206265          # shift per magnitude of colour, arcsec east, north
    th=np.degrees(np.arctan2(J[1,0]-sg*J[0,1],J[0,0]+sg*J[1,1]))
    return dict(ra0=float(ra0),de0=float(de0),e1=float(e1),e2=float(e2),p1=float(p1),p2=float(p2),err=float(ej/scl/2),scale=float(206265/scl),hand=int(sg),theta=float(th),ce=float(q[0]),cn=float(q[1]),cerr=float(dc/scl*206265),n=int(w.sum()),rms=float(np.sqrt(np.mean(np.r_[rx[w],ry[w]]**2))/scl*206265),fr=float(sc*57.2958))
def T(ra,de,lst,lat):
    """vector towards the zenith, length tan z, (east, north)"""
    H=np.radians(lst-ra); d,f=np.radians(de),np.radians(lat); cz=np.sin(f)*np.sin(d)+np.cos(f)*np.cos(d)*np.cos(H); return np.cos(f)*np.sin(H)/cz,(np.sin(f)*np.cos(d)-np.cos(f)*np.sin(d)*np.cos(H))/cz,np.degrees(np.arcsin(cz))
def measure(z,epoch):
    """linear fit for small fields or few stars, second order otherwise"""
    r=jac(z,epoch,order=1)
    if r and not(r['fr']<.6 or r['n']<400):
        r2=jac(z,epoch,order=2)
        if r2: r=r2
    return r
