"""Raw tables -> compact CSV files for the bundle: plates.csv, squeeze.csv, star_years.csv"""
import csv,json,re,sys,os; sys.path.insert(0,'D:/hunter_scratch/goal_misdated_images/run6/code'); B='D:/hunter_scratch/goal_misdated_images/run6/'; OUT=B+'final/'
from ch_load import load
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): R=load()
have={r['filename'] for r in R}
# eight records of Xinglong with two exposures and surplus commas: read from the left up to START_O and from the right from FILENAME on
rd=csv.reader(open(B+'china/Naoc.csv',encoding='utf8')); h=[x.replace('image_','') for x in next(rd)]; fx=[]
for r in rd:
    if len(r)!=len(h):
        k=[i for i,v in enumerate(r) if re.match(r'^BJ\d{4}[A-Z]+\d+[a-z]?\d{3}$',v)]
        if k and r[k[0]] not in have:
            d=dict(zip(h[:h.index('stop_o')+1],r[:h.index('stop_o')+1])); d.update(dict(zip(h[h.index('filename'):],r[k[0]:]))) ; d['exp_o']='+'.join(r[h.index('exp_o'):h.index('exp_o')+2]) if re.match(r'^[\d.]+m$',r[h.index('exp_o')+1]) else r[h.index('exp_o')]; d['filter_o']='two filters'; tail=r[-len(h)+h.index('imagetyp'):]
            # astrometry sits at a fixed distance from the right end
            for q in ('naxis1','crval1','crval2','cd1_1','cd2_1','year'): d[q]=r[h.index(q)-len(h)] if q not in('naxis1',) else r[h.index('naxis1')]
            fx.append(d)
print('records read by hand rule',len(fx),[(d['filename'],d['date_o'],d['start_o'],d['exp_o'],d['crval1'],d['crval2']) for d in fx])
R+=fx
for r in R: r['filename']=r['filename'].split(',')[0]
F=['filename','tele_id','cd_pla','object','date_o','start_o','exp_o','filter_o','imagetyp','crval1','crval2','naxis1','cd1_1','cd2_1']
w=csv.writer(open(OUT+'plates.csv','w',newline='',encoding='utf8'),lineterminator='\n'); w.writerow(F); [w.writerow([str(r.get(k,'')).replace('\u2013','-').replace('\u2014','-') for k in F]) for r in sorted(R,key=lambda r:r['filename'])]
print(len(R),'records',len({r['filename'] for r in R}),'different')
S={}
for l in open(B+'china/refr.jsonl',encoding='utf8'):
    j=json.loads(l)
    S[j['name']]=j
C={}
for f in ('census_first1700.jsonl','census.jsonl'):
    for l in open(B+'china/'+f,encoding='utf8'):
        try: j=json.loads(l)
        except: continue
        if 'sha256' in j: C[j['name']]=j
w=csv.writer(open(OUT+'squeeze.csv','w',newline='',encoding='utf8'),lineterminator='\n'); w.writerow(['filename','stars','ra0','de0','e1','e2','err','rms_arcsec','star_list_sha256'])
n=0
for k in sorted(S):
    j=S[k]
    if 'e1' in j: w.writerow([k,j['n'],'%.5f'%j['ra0'],'%.5f'%j['de0'],'%.4e'%j['e1'],'%.4e'%j['e2'],'%.3e'%j['err'],'%.3f'%j['rms'],C.get(k,{}).get('sha256','')]); n+=1
print(n,'squeezes')
w=csv.writer(open(OUT+'star_years.csv','w',newline='',encoding='utf8'),lineterminator='\n'); w.writerow(['filename','stars','epoch','err','epoch2','err2','quarters','star_list_sha256']); n=0
for k in sorted(C):
    j=C[k]
    if 'epoch' in j: w.writerow([k,j['n'],'%.3f'%j['epoch'],'%.3f'%j['err'],'%.3f'%j['epoch2'] if 'epoch2' in j else '','%.3f'%j['err2'] if 'err2' in j else '',' '.join('%.3f:%.3f'%(q[0],q[1]) if q else '-' for q in j.get('quarters',[])),j['sha256']]); n+=1
print(n,'star years of',len(C),'lists')
