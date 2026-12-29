"""Direct check of the exchanged column names: eight stars of one star list of the archive against Gaia DR3 (mirror of VizieR)"""
import sys,csv,urllib.request,urllib.parse; B='D:/hunter_scratch/goal_misdated_images/run6/'; sys.path.insert(0,B+'code'); import census
n='BJ8203SD1460001'; b=census.get(n); L=[l.split() for l in b.decode('latin1').split('\n') if l.strip() and l.lstrip()[0]!='#']; L=[l for l in L if len(l)==23 and 0<float(l[19])<15][:8]; ids=[l[22] for l in L]
q='SELECT Source, Gmag, BPmag, RPmag FROM "I/355/gaiadr3" WHERE Source IN (%s)'%','.join(ids)
t=''
for i in ids: t+=urllib.request.urlopen(urllib.request.Request('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/355/gaiadr3&-out=Source&-out=Gmag&-out=BPmag&-out=RPmag&Source='+i,headers={'User-Agent':'generic-client/1.0'}),timeout=90).read().decode()


G={}
for l in t.split('\n'):
    p=l.split('\t')
    if len(p)==4 and p[0].strip().isdigit(): G[p[0].strip()]=[x.strip() for x in p[1:]]
w=csv.writer(open(B+'final/receipts/gaia_colour_columns.csv','w',newline=''),lineterminator='\n'); w.writerow(['source_id','archive_phot_g_mean_mag','archive_phot_r_mean_mag','archive_phot_b_mean_mag','gaia_dr3_g','gaia_dr3_bp','gaia_dr3_rp'])
for l in L:
    print(l[22],l[19:22],G.get(l[22]))
    if l[22] in G: w.writerow([l[22],*l[19:22],*G[l[22]]])
