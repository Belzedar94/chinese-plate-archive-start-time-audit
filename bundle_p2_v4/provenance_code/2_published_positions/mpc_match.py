"""Published asteroid positions (MPC) against plates: PROTOCOL_2 part E."""
import sys,json,re,io,contextlib,math; sys.path.insert(0,'D:/hunter_scratch/goal_misdated_images/run6/code'); import numpy as np
with contextlib.redirect_stdout(io.StringIO()): exec(open('D:/hunter_scratch/goal_misdated_images/run6/code/ch_clock.py').read())
B='D:/hunter_scratch/goal_misdated_images/run6/'; ST={'330':'ZT','327':'BJ','337':'SH','286':'YN','334':'QD','324':'BJ'}; O=[]
for f in ('NumObs','UnnObs','CmtObs'):
    for l in open(B+'mpc/'+f+'.txt',encoding='latin1'):
        l=l.rstrip('\n'); 
        if len(l)<80 or l[14] in 'CSBR' and l[15:19]>'1996': continue
        try: y=int(l[15:19]); 
        except: continue
        if y>1999: continue
        d=float(l[23:32]); j=jd0('%04d-%02d-01'%(y,int(l[20:22])))+d-1; ra=15*(int(l[32:34])+int(l[35:37])/60+float(l[38:44] or 0)/3600); s=-1 if l[44]=='-' else 1; de=s*(int(l[45:47])+int(l[48:50])/60+float(l[51:56].strip() or 0)/3600)
        # B1950 published positions are stored by the MPC in J2000
        O.append((ST[l[77:80]],j,ra,de,l[:12].strip(),l[14],l[77:80],len(l[23:32].strip()),l))
print('published positions before 2000:',Counter(o[0] for o in O))
def half(r): return float(r['imagew'])/2*3600*float(np.hypot(float(r['cd1_1']),float(r['cd2_1'])))/3600/1.0 if r.get('imagew') else 4
pl=defaultdict(list)
for x in rows: pl[x[1]].append(x)
M=[]
for o in O:
    for x in pl[o[0]]:
        if abs(o[1]-(x[3]+.5))>2: continue
        # field half width in degrees
        try: h=float(x[0]['naxis1'])/2*math.hypot(float(x[0]['cd1_1']),float(x[0]['cd2_1']))
        except: h=4
        dr=(o[2]-x[6]+180)%360-180
        if abs(dr*math.cos(math.radians(o[3])))<h and abs(o[3]-x[7])<h: M.append((o,x))
print('pairs position in plate within 2 days',len(M),Counter((o[0],x[2]) for o,x in M))
def test(M,shift=0):
    R=defaultdict(set); P=defaultdict(lambda:defaultdict(int))
    for o,x in M:
        for h in ('UT','BT civil','BT evening','12h evening','LST evening'):
            t=hyp[h](x[3],x[4],x[1])+x[5]/2/1440+shift/24
            if abs(o[1]-t)*1440<3: R[(x[1],x[2],h)].add(x[0]['filename']); P[x[0]['filename']][h]+=1
    return R,P
R,P=test(M); N=defaultdict(set)
for o,x in M: N[(x[1],x[2])].add(x[0]['filename'])
print('plates with a published position inside and within 2 days',{k:len(v) for k,v in N.items()})
for k in sorted(R): print(k,'plates matched',len(R[k]),'chance',[len(test(M,s)[0].get(k,())) for s in (1,2,3,5,7,11)])
json.dump({k:dict(v) for k,v in P.items()},open(B+'china/mpc_plates.json','w'))
import pickle; pickle.dump([(o,x[0]['filename']) for o,x in M],open(B+'china/mpc_pairs.pkl','wb'))
