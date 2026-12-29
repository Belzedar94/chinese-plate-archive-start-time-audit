"""Published positions of the Minor Planet Center that lie on a plate, near its recorded time under any clock, and the place our orbit gives for the published time.
Only raw things are written: the MPC line, the place from the orbit and its motion. Everything else is computed in the bundle."""
import sys,pickle,csv,re; B='D:/hunter_scratch/goal_misdated_images/run6/'; sys.path[:0]=[B+'final/code',B+'image/code',B+'code']; import numpy as np, table as T; from collections import Counter; from ephem import A,eph
P={p['name']:p for p in T.plates()}; M=pickle.load(open(B+'china/mpc_pairs.pkl','rb')); E=eph(); IX={}
for i,n in enumerate(E.name):
    m=re.match(r'^(\d+)',str(n))
    if m: IX[int(m[1])]=i
LL={'330':(118.821,32.067),'327':(117.577,40.396),'337':(121.187,31.096),'286':(102.788,25.025),'334':(120.32,36.07),'324':(116.3,40.1)}
def packed(s):
    try: return int(s) if s[0].isdigit() else (ord(s[0])-55 if s[0].isupper() else ord(s[0])-61)*10000+int(s[1:])
    except Exception: return None
R=[]
for o,nm in sorted(M,key=lambda a:(a[1],a[0][1],a[0][8])):
    p=P.get(nm)
    if p is None or p['h'] is None or p['j'] is None: continue
    q=(o[1]-(p['j']+p['h']/24))*1440
    if -60<q<120 or -540<q<-360: R.append([nm,o[8].rstrip(),o[1],o[6],IX.get(packed(o[8][:5])) if len(o[8][:5].strip())==5 else None])
G={}
for st in {r[3] for r in R}:
    k=[i for i,r in enumerate(R) if r[3]==st and r[4] is not None]; k.sort(key=lambda i:R[i][2])
    for a in range(0,len(k),400):
        s=k[a:a+400]; I=np.array([R[i][4] for i in s]); t=np.array([R[i][2] for i in s]); u,_=A.predict(E,I,t,*LL[st]); w,_=A.predict(E,I,t+1/144.,*LL[st])
        for q,i in enumerate(s):
            if not E.ep[0]+1<R[i][2]<E.ep[-1]-1: continue
            ra,de=np.degrees(np.arctan2(u[q][1],u[q][0]))%360,np.degrees(np.arcsin(u[q][2])); v=A.tan(np.stack([u[q],w[q]]),float(ra),float(de)); G[i]=(ra,de,*((v[1]-v[0])/10))
w=csv.writer(open(B+'final/data/published_positions.csv','w',newline='',encoding='utf8'),lineterminator='\n'); w.writerow(['filename','mpc_record','orbit_ra_deg','orbit_dec_deg','orbit_motion_east_arcsec_per_min','orbit_motion_north_arcsec_per_min'])
for i,r in enumerate(R): g=G.get(i); w.writerow([r[0],r[1],*(('%.5f'%g[0],'%.5f'%g[1],'%.4f'%g[2],'%.4f'%g[3]) if g else ('','','',''))])
print(len(R),'positions',len(G),'with an orbit',Counter(r[0][:2] for r in R))
