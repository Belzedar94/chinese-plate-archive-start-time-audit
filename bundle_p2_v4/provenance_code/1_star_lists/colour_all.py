import sys,os,csv,glob,numpy as np; B='D:/hunter_scratch/goal_misdated_images/run6/'; sys.path.insert(0,B+'final/code'); import colour
O=B+'china/colour_terms.csv'; done={r['filename'] for r in csv.DictReader(open(O))} if os.path.exists(O) else set(); new=not done; f=open(O,'a',newline=''); w=csv.writer(f,lineterminator='\n')
if new: w.writerow(['filename','stars','colour_term','err'])
for p in sorted(glob.glob(B+'china/stars/BJ??03*.npz')):
    n=os.path.basename(p)[:-4]
    if n in done: continue
    try:
        with np.load(p) as z: r=colour.term(z['pos'],z['rest'])
    except Exception as e: print(n,repr(e)[:80]); continue
    if r: w.writerow([n,r[2],'%.3f'%r[0],'%.3f'%max(r[1],.001)])
f.close()
