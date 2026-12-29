import numpy as np
D='D:/hunter_scratch/goal_misdated_images/'; z=[np.load(D+p+'/meta.npz') for p in ('run2/eph','run2/eph82','run6/eph55')]
a=z[0]['name']; b=z[1]['name']; c=z[2]['name']; print(len(a),len(b),len(c),(a==b).all()); ix={n:i for i,n in enumerate(a)}; k=np.array([ix[n] for n in c]); assert (a[k]==c).all() and len(set(k))==len(k)
n0,n1,n2=int(z[0]['n']),int(z[1]['n']),int(z[2]['n']); ep=np.r_[z[0]['ep'][:n0],z[1]['ep'][1:n1],z[2]['ep'][1:n2]]; print(ep[0],ep[-1],np.unique(np.diff(ep)))
O=D+'run6/ephall/'
for q,t in (('P','f8'),('V','f4')):
    m=np.lib.format.open_memmap(O+q+'.npy','w+',t,(len(ep),len(k),3)); j=0
    for p,s,n in (('run2/eph',0,n0),('run2/eph82',1,n1),('run6/eph55',1,n2)):
        A=np.load(D+p+'/'+q+'.npy',mmap_mode='r')
        for i in range(s,n): m[j]=A[i][k] if p!='run6/eph55' else A[i]; j+=1
    assert j==len(ep); m.flush()
np.savez(O+'meta.npz',ep=ep,n=len(ep),H=z[2]['H'],G=z[2]['G'],name=c); print('done')
