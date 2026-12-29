"""colour term of the whole plate and its quarters for every measured plate of the Xinglong 60/90 cm telescope (quarters), others whole plate only"""
import csv,os,sys,numpy as np; B='D:/hunter_scratch/goal_misdated_images/run6/'; sys.path.insert(0,B+'final/code'); import colour,table as T
S=B+'china/stars/'; C={r['filename']:r for r in csv.DictReader(open(B+'china/colour_terms.csv'))}; O=B+'china/colour_quarters.csv'; old={r['filename']:r['quarters'] for r in csv.DictReader(open(O))} if os.path.exists(O) else {}
P={p['name']:p for p in T.plates()}; w=csv.writer(open(B+'final/data/star_colours.csv','w',newline='',encoding='utf8'),lineterminator='\n'); w.writerow(['filename','stars','colour_term','err','quarters']); f=open(O,'a',newline=''); g=csv.writer(f,lineterminator='\n')
if not old: g.writerow(['filename','quarters'])
def quarters(n):
    with np.load(S+n+'.npz') as z: pos,rest=z['pos'],z['rest']
    mx,my=np.median(pos[:,0]),np.median(pos[:,1]); q=[]
    for a in (0,1):
        for b in (0,1):
            s=((pos[:,0]>mx)==a)&((pos[:,1]>my)==b); r=colour.term(pos[s],rest[s]) if s.sum()>=60 else None; q.append('%.3f'%r[0] if r and r[2]>=100 else '-')
    return ' '.join(q)
n=0
for k in sorted(C):
    if k not in P or P[k]['site']!='BJ' or P[k]['tel']!='03' and k!='BJ8204DA1643001': continue
    c=C[k]; q=''
    if True:
        q=old.get(k)
        if q is None: q=quarters(k); g.writerow([k,q])
    w.writerow([k,c['stars'],c['colour_term'],c['err'],q]); n+=1
print(n)
