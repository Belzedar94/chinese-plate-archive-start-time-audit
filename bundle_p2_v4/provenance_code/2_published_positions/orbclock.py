"""Orbit time of every published position of the Chinese stations before 2000. PROTOCOL_3."""
import sys,json,re,pickle; sys.path.insert(0,'D:/hunter_scratch/goal_misdated_images/run6/image/code'); sys.path.insert(0,'D:/hunter_scratch/goal_misdated_images/run6/code'); import numpy as np
from ephem import A,eph
E=eph(); IX={}
for i,n in enumerate(E.name):
    m=re.match(r'^(\d+)',str(n)); 
    if m: IX[int(m[1])]=i
print(len(IX),'numbered orbits')
LL={'330':(118.821,32.067),'327':(117.577,40.396),'337':(121.187,31.096),'286':(102.788,25.025),'334':(120.32,36.07),'324':(116.3,40.1)}
def packed(s):
    try: return int(s) if s[0].isdigit() else (ord(s[0])-55 if s[0].isupper() else ord(s[0])-61)*10000+int(s[1:])
    except: return None
import datetime as dt
L=[l.rstrip('\n') for l in open('D:/hunter_scratch/goal_misdated_images/run6/mpc/NumObs.txt',encoding='latin1')]; L=[l for l in L if l[15:19]<'2000' and len(l)==80]
out=[]
by={}
for l in L: by.setdefault(l[77:80],[]).append(l)
for st,Q in by.items():
    idx=[];ut=[];ra=[];de=[];keep=[]
    for l in Q:
        n=packed(l[:5]); 
        if n not in IX: continue
        j=dt.date(int(l[15:19]),int(l[20:22]),1).toordinal()+1721424.5+float(l[23:32])-1; s=-1 if l[44]=='-' else 1
        idx.append(IX[n]); ut.append(j); ra.append(15*(int(l[32:34])+int(l[35:37])/60+float(l[38:44].strip() or 0)/3600)); de.append(s*(int(l[45:47])+int(l[48:50])/60+float(l[51:56].strip() or 0)/3600)); keep.append(l)
    idx=np.array(idx);ut=np.array(ut);ra=np.array(ra);de=np.array(de); lon,lat=LL[st]; o=np.argsort(ut); 
    for a in range(0,len(o),400):
        k=o[a:a+400]; u,V=A.predict(E,idx[k],ut[k],lon,lat); u2,_=A.predict(E,idx[k],ut[k]+1/144.,lon,lat)
        for q,i in enumerate(k):
            x=A.tan(np.stack([u[q],u2[q],A.unit(ra[i],de[i])]),float(ra[i]),float(de[i])); d=x[2]-x[0]; v=(x[1]-x[0])/10; sp=np.hypot(*v); out.append((keep[i],float(ut[i]),float(sp),float(d@v/sp/sp),float((d[0]*v[1]-d[1]*v[0])/sp),float(np.hypot(*d)),float(V[q])))
pickle.dump(out,open('D:/hunter_scratch/goal_misdated_images/run6/china/orb.pkl','wb'))
r=np.array([o[1:] for o in out]); print(len(out),'positions'); 
for st in by:
    k=np.array([o[0][77:80]==st for o in out]); g=k&(r[:,4]<30)&(r[:,1]>.25); print(st,k.sum(),'within 30 arcsec',(k&(r[:,4]<30)).sum(),'time error (min) median %.2f scatter %.1f'%(np.median(r[g,2]),1.4826*np.median(abs(r[g,2]-np.median(r[g,2])))) if g.sum() else '')
