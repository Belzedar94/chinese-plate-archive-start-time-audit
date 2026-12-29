"""Sources of the scans within 400 arcsec of the published places of asteroids. usage: trail_pack.py OUT.csv PLATE ..."""
import csv,sys,numpy as np; B='D:/hunter_scratch/goal_misdated_images/run6/'; sys.path.insert(0,B+'final/code'); import published as Pu
W=csv.writer(open(sys.argv[1],'w',newline='',encoding='utf8'),lineterminator='\n'); W.writerow(['filename','mpc_record','east_arcsec','north_arcsec','length_arcsec','width_arcsec','angle_deg'])
for n in sorted(sys.argv[2:]):
    z=np.load(B+f'image/run/{n}_src.npz'); a0,d0=np.radians(float(z['ra0'])),np.radians(float(z['de0']))
    for r in sorted((r for r in Pu.load() if r['filename']==n),key=lambda r:r['mpc_record']):
        a,d=np.radians(r['ra']),np.radians(r['de']); c=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(a-a0)
        xy=np.array([np.cos(d)*np.sin(a-a0)/c,(np.cos(d0)*np.sin(d)-np.sin(d0)*np.cos(d)*np.cos(a-a0))/c])*206264.806; D=z['X']-xy; g=-np.arctan2(np.sin(d0)*np.sin(a-a0),np.cos(a-a0)); k=np.where(np.hypot(*D.T)<400)[0]
        # g: turn of north between the centre of the plate and this place. East and north are the ones of the place itself
        x=D[k,0]*np.cos(g)-D[k,1]*np.sin(g); y=D[k,0]*np.sin(g)+D[k,1]*np.cos(g); o=np.lexsort((y,x))
        for i in o: W.writerow([n,r['mpc_record'],'%.2f'%x[i],'%.2f'%y[i],'%.1f'%z['len'][k[i]],'%.1f'%z['wid'][k[i]],'%.0f'%((z['ang'][k[i]]+np.degrees(g))%180)])
