"""results.csv and draw.csv of the image test, from the packed plates only"""
import sys,json,csv,os,glob; B='D:/hunter_scratch/goal_misdated_images/run6/'; sys.path.insert(0,B+'final/code'); import image_test as I
O=B+'final/data/image_test/'; have={os.path.basename(f)[:-4] for f in glob.glob(O+'*.npz')}; RES={}
for l in open(B+'image/results2.jsonl'): j=json.loads(l); RES[j['plate']]=j
G={'TARGET':'chosen for its date','WRONG':'record of another plate','BJ03':'drawn, Xinglong 60/90 cm','BJ04':'drawn, Xinglong 40 cm','ZT':'drawn, Purple Mountain'}; rows=[]
T_=json.load(open(B+'image/target.json')); S=json.load(open(B+'image/sample.json'))
A_=[x for x in T_ if x['group']=='TARGET']
for i,x in enumerate(A_): x['rank'],x['wanted']=i,len(A_)
for x in S+[t for t in T_ if t['plate'] not in {s['plate'] for s in S}]:
    n=x['plate']; r=RES.get(n)
    st='reserve, not needed' if x['rank']>=x['wanted'] else 'tested' if n in have else 'star match failed' if r and ('error' in r or r.get('rms',99)>3) else 'no star service gave a full list'; rows.append([n,G[x['group']],x['rank'],x['wanted'],st])
def out(f,h,rows):
    w=csv.writer(open(O+f,'w',newline='',encoding='utf8'),lineterminator='\n'); w.writerow(h); w.writerows(rows)
out('draw.csv',['filename','group','rank','wanted','state'],sorted(rows,key=lambda r:(r[1],r[2])))
old={r['filename']:r for r in I.results()} if os.path.exists(O+'results.csv') and '--all' not in sys.argv else {}
L=[old[n] if n in old and list(old[n])[1]=='exposure_min' else I.replay(n) for n in sorted(have)]; out('results.csv',list(L[0]),[list(r.values()) for r in L]); print(len(L),'plates',[r[0] for r in rows if r[4]=='tested'])
