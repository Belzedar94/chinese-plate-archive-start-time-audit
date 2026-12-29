"""A sample of star lists for the offline replay of the squeeze: drawn by hash per observatory, plus the plates of the special nights"""
import sys,os,hashlib,json,shutil,numpy as np; B='D:/hunter_scratch/goal_misdated_images/run6/'; sys.path.insert(0,B+'final/code'); import table as T,refraction as F
O=B+'final/data/star_lists'; shutil.rmtree(O,ignore_errors=True); os.makedirs(O); S={r['filename']:r for r in T.read('squeeze.csv')}; h=lambda n:hashlib.sha256(('replay '+n).encode()).hexdigest(); P={p['name']:p for p in T.plates()}
L=[]
import re
OKN=re.compile(r"[A-Za-z0-9_.-]+")
for s,k in (('BJ',12),('ZT',16),('SH',10),('YN',6),('QD',4)): L+=sorted((n for n in S if n[:2]==s and n in P and P[n]["j"] and P[n]["h"] is not None and OKN.fullmatch(n)),key=h)[:k]
L+=[n for n in ('BJ8603SD2737001','BJ8603SD2738001','BJ8603SD2739001','BJ8603SD2776001','BJ8603SD2781001','SH9001V90010001') if n in S and n not in L]; tot=0; worst=0
import csv
out=lambda f:list(csv.DictReader(open(B+'final/outputs/'+f,encoding='utf8')))
FL=out('filters_checked.csv'); st=[r['filename'] for r in FL if r['group']]; by=sorted((r['date'],r['START_O'],r['filename']) for r in FL if r['class_by_the_record']=='blue' and not r['group'] and r['START_O']!='-999'); around=[n for d,t,n in by if '1983-01-20'<=d<='1983-01-23' or '1980-09-11'<=d<='1980-09-12'][:24]
plain=sorted((r['filename'] for r in FL if not r['group']),key=h)[:12]
more=[r['filename'] for r in out('records_of_other_plates.csv')]+['BJ8303SD185%d001'%i for i in range(4,8)]+['BJ8104DA2993001']+[r['filename'] for r in out('years_from_star_motions.csv')]+st+around+plain
for n in more:
    if n in S and n not in L and OKN.fullmatch(n): L.append(n)
    elif n not in S: print('no list',n)
for n in L:
    z=np.load(B+'china/stars/'+n+'.npz')
    np.savez_compressed(f'{O}/{n}.npz',pos=z['pos'],rest=z['rest']); tot+=os.path.getsize(f'{O}/{n}.npz')
    r=F.squeeze(z['pos'],z['rest'],F.year_of(n)); q=S[n]; d=max(abs(r['e1']-float(q['e1'])),abs(r['e2']-float(q['e2']))); worst=max(worst,d/float(q['err']))
    if d>.02*float(q['err']): print(n,r['stars'],q['stars'],r['e1'],q['e1'],r['e2'],q['e2'],q['err'])
print(len(L),'lists',tot/1e6,'MB, largest difference in errors',worst)
