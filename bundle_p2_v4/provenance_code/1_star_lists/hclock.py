"""Blind hour angle and star time of a plate from the refraction squeeze. usage of blind(): only the star list, the place of the observatory and the sky position go in."""
import numpy as np, refr
LAT={'SH':31.096,'BJ':40.396,'ZT':32.067,'YN':25.025,'QD':36.07}; LON={'SH':121.187,'BJ':117.577,'ZT':118.821,'YN':102.788,'QD':120.32}
AA={'SH':2.80e-4*1.02,'QD':2.80e-4*1.01,'BJ':2.80e-4*.91,'ZT':2.80e-4*.98,'YN':2.80e-4*.79}; BB=1.15e-3
SYS=1.3e-5; REL=.04; ESC=1.4
def pred(c,ra,de,lst):
    te,tn,al=refr.T(ra,de,np.asarray(lst,'f8'),LAT[c]); t2=te*te+tn*tn; f=AA[c]*(1-3*BB*(1+t2)+BB); return -f*(te*te-tn*tn)/2,-f*te*tn,al
def chi2(c,r,lst):
    e1,e2,al=pred(c,r['ra0'],r['de0'],lst); s2=SYS**2+(ESC*r['err'])**2+(REL**2)*(e1*e1+e2*e2); q=((r['e1']-e1)**2+(r['e2']-e2)**2)/s2+np.log(s2/(SYS**2+(ESC*r['err'])**2)); return np.where(al>8,q,1e4),al
def blind(c,r):
    """best star time and the ranges of star time with chi2 within 9 of the best (field at least 8 degrees up)"""
    g=np.arange(0,360,.25); q,al=chi2(c,r,g); i=int(q.argmin()); ok=q-q[i]<9; ed=np.flatnonzero(ok!=np.roll(ok,1)); iv=[]
    if ok.all(): iv=[(0.,360.)]
    else:
        st=[j for j in ed if ok[j]]
        for s in st:
            k=s
            while ok[(k+1)%len(g)]: k+=1
            iv.append((float(g[s]),float(g[s]+(k-s)*.25)))
    return dict(lst=float(g[i]),chi=float(q[i]),iv=iv,width=float(ok.sum()*.25),alt=float(al[i]))
