"""Published positions drawn by hash: the place and motion JPL Horizons gives for the same asteroid, time and observatory.
part 'orbits': 40 of the positions with an orbit of our own. part 'before 1953': 60 positions of Purple Mountain from the years our orbits do not reach."""
import sys,csv,hashlib,json,re,time,urllib.request,urllib.parse; from concurrent.futures import ThreadPoolExecutor; B='D:/hunter_scratch/goal_misdated_images/run6/'; sys.path.insert(0,B+'final/code'); import published,table as T
LL={'330':(118.821,32.067),'327':(117.577,40.396),'334':(120.32,36.07)}; Q={p['name']:p for p in T.plates()}
def packed(s): return int(s) if s[0].isdigit() else (ord(s[0])-55 if s[0].isupper() else ord(s[0])-61)*10000+int(s[1:])
def pick(R,key,n):
    seen=set(); L=[]
    for r in sorted(R,key=lambda r:hashlib.sha256((key+' '+r['mpc_record']).encode()).hexdigest()):
        if r['mpc_record'] not in seen: seen.add(r['mpc_record']); L.append(r)
    return L[:n]
A=published.load(); a=pick([r for r in A if r['time_error'] is not None and r['miss']<30 and r['speed']>.25],'horizons',40)
b=pick([r for r in A if r['station']=='330' and r['jd']<2434370 and r['mpc_record'][:5].strip() and Q[r['filename']]['exp'] and Q[r['filename']]['exp']>=10 and abs((r['jd']-Q[r['filename']]['j']-Q[r['filename']]['h']/24)*1440-Q[r['filename']]['exp']/2)<.6],'early',60); print(len(a),len(b),flush=True)
def ask(x):
    part,r=x; n=packed(r['mpc_record'][:5]); lo,la=LL[r['station']]
    q=dict(format='json',COMMAND=f"'{n};'",OBJ_DATA='NO',MAKE_EPHEM='YES',EPHEM_TYPE='OBSERVER',CENTER="'coord@399'",COORD_TYPE='GEODETIC',SITE_COORD=f"'{lo},{la},0.2'",TLIST=f"'{r['jd']:.6f}'",TLIST_TYPE='JD',QUANTITIES="'1,3'",ANG_FORMAT='DEG',CSV_FORMAT='YES',EXTRA_PREC='YES')
    u='https://ssd.jpl.nasa.gov/api/horizons.api?'+urllib.parse.urlencode(q)
    for k in range(5):
        try:
            t=json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={'user-agent':'generic-client/1.0'}),timeout=60).read())['result']; f=[x.strip() for x in re.search(r'\$\$SOE\n(.*)\n\$\$EOE',t)[1].split(',')]; nm=re.search(r'Target body name: (.*?)\s*\{',t)[1]
            return [part,r['mpc_record'],nm,'%.5f'%float(f[3]),'%.5f'%float(f[4]),'%.4f'%(float(f[5])/60),'%.4f'%(float(f[6])/60)]
        except Exception as e: err=repr(e); time.sleep(4)
    print(r['mpc_record'],err,flush=True)
with ThreadPoolExecutor(2) as p: out=[x for x in p.map(ask,[('orbits',r) for r in a]+[('before 1953',r) for r in b]) if x]
w=csv.writer(open(B+'final/data/horizons_places.csv','w',newline='',encoding='utf8'),lineterminator='\n'); w.writerow(['part','mpc_record','horizons_target','ra_deg','dec_deg','motion_east_arcsec_per_min','motion_north_arcsec_per_min']); w.writerows(sorted(out)); print(len(out),'written')
