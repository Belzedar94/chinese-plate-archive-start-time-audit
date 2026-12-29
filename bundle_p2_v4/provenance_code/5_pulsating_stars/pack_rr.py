"""light curves of the pulsating stars -> two tables: stars (Gaia) and points (brightness on the plates). No time is copied: times come from plates.csv"""
import json,csv,os,sys,warnings; warnings.simplefilter('ignore'); sys.path.insert(0,'final/code'); import table as T; from astropy.io import fits; import hashlib
S=json.load(open('rr/stars.json')); P={p['name']:p for p in T.plates()}; st=[]; pt=[]; other=0; diff=0
for s in S:
    f='rr/lc/'+s['Source']; have=os.path.exists(f); n=0
    if have:
        for r in fits.open(f)[1].data:
            name=str(r['FILENAME']).strip(); m,q=float(r['MAG_CORR']),float(r['FIT SIGMA'])
            if name not in P: other+=1; continue
            a=P[name]; diff+=(str(r['observation date']).strip()!=a['date'][:10]) or (str(r['exposure start']).strip() not in (a['start'][:8],'' if a['start']=='-999' else a['start'][:8]))
            if m==m and q==q: pt.append((s['Source'],name,str(r['OBS BAND']).strip(),'%.3f'%m,'%.3f'%q,str(r['observation date']).strip(),str(r['exposure start']).strip())); n+=1
    st.append([s['Source'],*('%.5f'%float(s[k]) for k in ('RA_ICRS','DE_ICRS')),'%.3f'%float(s['Gmagavg']),'%.3f'%float(s['ptpG']),'%.9f'%float(s['PF']),'%.2e'%float(s['e_PF']),'%.6f'%float(s['EpochG']),*(('%.4f'%float(s[k]) if s[k] else '') for k in ('R21G','R31G','phi21G','phi31G')),s['nBJ'],s['nZT'],'yes' if have else 'no',hashlib.sha256(open(f,'rb').read()).hexdigest() if have else ''])
os.makedirs('final/data/pulsating',exist_ok=True)
def w(f,h,r): x=csv.writer(open('final/data/pulsating/'+f,'w',newline='',encoding='utf8'),lineterminator='\n'); x.writerow(h); x.writerows(r)
w('stars.csv',['source','ra_deg','dec_deg','g_mag','g_range_mag','period_d','period_error_d','epoch_bjd_minus_2455197_5','r21','r31','phi21','phi31','plates_xinglong','plates_purple_mountain','in_release','file_sha256'],sorted(st)); w('points.csv',['source','filename','band','mag','sigma_mag','published_date','published_start'],sorted(pt)); print(len(st),'stars',len(pt),'points; plates not in the table',other,'date or time differs from the plate table',diff)
