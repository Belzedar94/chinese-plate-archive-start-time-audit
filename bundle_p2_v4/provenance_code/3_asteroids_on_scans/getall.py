import sys,json,os,subprocess
B='D:/hunter_scratch/goal_misdated_images/run6/image/'; SC={'BJ03':2.3,'BJ04':2.6,'SH01':1.2,'ZT09':2.3,'ZT10':2.3,'ZT11':2.3}
S=json.load(open(B+'sample.json')); S=[x for x in S if x['rank']<x['wanted']]; S.sort(key=lambda x:(x['rank'],x['group'])); k,m=int(sys.argv[1]),int(sys.argv[2])
for x in S[k::m]:
    o=B+'run/'+x['plate']+'.npz'
    if os.path.exists(o): continue
    subprocess.run([sys.executable,'-B',B+'code/fetch_cn.py',x['plate'],o[:-4]+'.part.npz',str(SC[x['tel']])]); 
    if os.path.exists(o[:-4]+'.part.npz'): os.replace(o[:-4]+'.part.npz',o)
