"""Published places of comets by the observatories of Qingdao (334) and Peking, Shaho Station (324): place and motion of JPL Horizons for the same time and MPC station code.
Revision 2 fix: uses official JPL Horizons MPC station topocentres CENTER='324@399' (Peking Observatory, Shaho Station: 116.3277 E, 40.1009917 N, 0.0396901 km) and CENTER='334@399' (Qingdao), NOT Xinglong coordinates for station 324."""
import sys,csv,json,re,time,urllib.request,urllib.parse; B='D:/hunter_scratch/goal_misdated_images/run6/'; sys.path.insert(0,B+'final/code'); import published,table as T
STATIONS={'324':'324@399','334':'334@399'}; DES={'0001P':'DES=1P;CAP<1990;NOFRAG','CJ73E':'DES=C/1973 E1;CAP;NOFRAG','0062P':'DES=62P;CAP<1966;NOFRAG'}
def key(l): return next(k for k in DES if l.replace(' ','').startswith(k) or l[4:9].strip()==k or l[4:].startswith(k))
seen={}
for r in published.load():
    if r['station'] in STATIONS and r['filename'][:2] in ('QD','BJ'): seen[r['mpc_record']]=r
out=[]
for l,r in sorted(seen.items()):
    k=[x for x in DES if x in l[:12]]
    if not k: print('no comet',repr(l[:14])); continue
    q=dict(format='json',COMMAND=f"'{DES[k[0]]};'",OBJ_DATA='NO',MAKE_EPHEM='YES',EPHEM_TYPE='OBSERVER',CENTER=f"'{STATIONS[r['station']]}'",TLIST=f"'{r['jd']:.6f}'",TLIST_TYPE='JD',QUANTITIES="'1,3'",ANG_FORMAT='DEG',CSV_FORMAT='YES',EXTRA_PREC='YES'); u='https://ssd.jpl.nasa.gov/api/horizons.api?'+urllib.parse.urlencode(q)
    for i in range(4):
        try:
            t=json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={'user-agent':'generic-client/1.0'}),timeout=60).read())['result']; f=[x.strip() for x in re.search(r'\$\$SOE\n(.*)\n\$\$EOE',t)[1].split(',')]; nm=re.search(r'Target body name: (.*?)\s*\{',t)[1]
            out.append(['comets',l,nm,'%.5f'%float(f[3]),'%.5f'%float(f[4]),'%.4f'%(float(f[5])/60),'%.4f'%(float(f[6])/60)]); break
        except Exception as e:
            if i==3: print(l[:30],repr(e),t[:300] if 't' in dir() else '')
            time.sleep(3)
csv.writer(open(B+'look/horizons_comets.csv','w',newline='',encoding='utf8'),lineterminator='\n').writerows(out); print(len(out),'of',len(seen))
