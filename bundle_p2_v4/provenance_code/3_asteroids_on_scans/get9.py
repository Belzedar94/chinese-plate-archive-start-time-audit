"""Fetch the scans of amendment 9. usage: get9.py K M"""
import sys,json,os,subprocess
B='D:/hunter_scratch/goal_misdated_images/run6/image/'; d=json.load(open(B+'draw9.json')); W=dict(short=4,long=2,N_before=3,N_after=4,T_before=3)
S=[n for i in range(5) for g in ('N_after','N_before','T_before') for n in d[g][:W[g]][i:i+1]] if sys.argv[1]=='s' else (d['short'][:4]+d['long'][:2])[int(sys.argv[1])::int(sys.argv[2])]
for n in S:
    o=B+'run/'+n+'.npz'
    if os.path.exists(o): continue
    subprocess.run([sys.executable,'-B',B+'code/fetch_cn.py',n,o[:-4]+'.part.npz','2.3'])
    if os.path.exists(o[:-4]+'.part.npz'): os.replace(o[:-4]+'.part.npz',o)
print('ALL DONE',sys.argv[1:],flush=True)
