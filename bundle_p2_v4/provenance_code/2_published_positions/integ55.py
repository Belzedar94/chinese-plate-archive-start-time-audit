"""Continue the orbits from the last stored state (Dec 1981) back to Dec 1953, asteroids that can become brighter than V 16.3."""
import numpy as np,time,os,sys
sys.path.insert(0,'D:/hunter_scratch/goal_misdated_images/run2/code'); D='D:/hunter_scratch/goal_misdated_images/run2/'; os.chdir(D+'eph82')
from integ2 import bodies,bvel,acc,dc,GM,CL2
z=np.load('meta.npz'); ep=z['ep']; n=int(z['n']); P=np.array(np.load('P.npy',mmap_mode='r')[n-1],dtype='f8'); V=np.array(np.load('V.npy',mmap_mode='r')[n-1],dtype='f8'); t=float(ep[n-1])
S=bodies(t)[0]; VS=bvel(t); r=P-S; v=V-VS; R=np.linalg.norm(r,axis=1); a=1/(2/R-(v*v).sum(1)/GM[0]); L=np.cross(r,v); e=np.sqrt(np.maximum(1-(L*L).sum(1)/GM[0]/a,0)); q=a*(1-e); best=z['H']+5*np.log10(q*np.maximum(q-1,.05)); k=best<16.0
P,V=np.ascontiguousarray(P[k]),np.ascontiguousarray(V[k]); print(len(k),'->',k.sum(),flush=True); h=-4.0; J0=2434700.5; A,B,C=dc.A,dc.B,dc.C; ns=12; ps=[P.copy()]; vs=[V.astype('f4')]; E=[t]; tt=time.time(); s=0
while t>J0:
    kp=[];kv=[]
    for i in range(ns):
        p=P.copy(); v=V.copy()
        for j in range(i):
            if A[i,j]!=0: p+=h*A[i,j]*kp[j]; v+=h*A[i,j]*kv[j]
        ti=t+C[i]*h; kp.append(v); kv.append(acc(p,v,bodies(ti),bvel(ti),GM,CL2))
    for i in range(ns):
        if B[i]!=0: P+=h*B[i]*kp[i]; V+=h*B[i]*kv[i]
    t+=h; s+=1
    if s%5==0: ps.append(P.copy()); vs.append(V.astype('f4')); E.append(t)
    if s%250==0: print(s,round(t,1),round(time.time()-tt),flush=True)
O='D:/hunter_scratch/goal_misdated_images/run6/eph55/'
np.save(O+'P.npy',np.array(ps)); np.save(O+'V.npy',np.array(vs)); np.savez(O+'meta.npz',ep=np.array(E),n=len(E),H=z['H'][k],G=z['G'][k],name=z['name'][k]); print('saved',len(E),E[0],E[-1],P.shape,round(time.time()-tt))
