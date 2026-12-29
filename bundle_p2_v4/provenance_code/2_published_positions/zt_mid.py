"""Purple Mountain: is START_O the start or the middle? From refraction only, per series and length of exposure. Fit: offset = a + b * half exposure; b = 1 start, b = 0 middle."""
import sys; sys.argv=['x']; exec(open('D:/hunter_scratch/goal_misdated_images/run6/code/ev2.py').read().split("if __name__")[0])
O=evaluate(); w=lambda a:(a+180)%360-180; G=defaultdict(list)
for n,(d,r) in O.items():
    x=RW[n]; b=r['blind']; e=ex(x[0])
    if d is None or x[1] not in('ZT','BJ') or not e or len(b['iv'])!=1 or b['width']>45: continue
    t=hyp['UT' if x[1]=='ZT' else 'BT civil'](x[3],x[4],x[1]); l=(gmst(t)+K.LON[x[1]])%360; q=w(np.mean(b['iv'][0])-l)*4/1.0027
    if abs(q)>120: continue
    m=re.match(r'^[A-Z]{2}\d\d..([A-Z]+)',n); s=m[1] if m else '?'; g='after' if x[0]['date_o']>=('1957-04-02' if x[2]=='11' else '1956-10-31') else 'before'
    G[(x[1],x[2],s,g if x[2] in('10','11') and x[1]=='ZT' else '')].append((q,e/2,b['width']*4/6,n))   # width of delta chi2 9 is about 6 sigma
for k in sorted(G):
    a=np.array([v[:3] for v in G[k]])
    if len(a)<8: continue
    s=np.hypot(a[:,2],4); W=np.ones(len(a))
    for _ in range(20):
        D=np.c_[np.ones(len(a)),a[:,1]]; C=np.linalg.inv((D/s[:,None]**2*W[:,None]).T@D); c=C@((D/s[:,None]**2*W[:,None]).T@a[:,0]); z=(a[:,0]-D@c)/s; W=1/np.maximum(1,abs(z)/2)
    m=lambda y:np.sum(W*y/s**2)/np.sum(W/s**2); se=1/np.sqrt(np.sum(W/s**2)); sc=max(1,1.4826*np.median(abs(z)))
    print(k,len(a),'mean offset from START_O %.1f +- %.1f min, mean half exposure %.1f'%(m(a[:,0]),se*sc,m(a[:,1])),'| fraction of half exposure %.2f +- %.2f'%(m(a[:,0])/m(a[:,1]),se*sc/m(a[:,1])),'| slope %.2f +- %.2f zero %.1f'%(c[1],np.sqrt(C[1,1])*sc,c[0]),'scatter/err %.2f'%sc)
