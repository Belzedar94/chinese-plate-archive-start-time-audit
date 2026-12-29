"""Gaia DR3 stars of a field: first from star lists already on disk, then MAST, ESA or VizieR, whichever answers, in boxes of 2 degrees, four at a time. The number of stars is checked against a count query where the service has one."""
import sys,os,time,re,io,json,glob,urllib.request,urllib.parse,numpy as np; from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import gaia; F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','run')
TAP={'MAST':('https://mast.stsci.edu/vo-tap/api/v0.1/gaiadr3/sync','dbo.gaia_source'),'ESA':('https://gea.esac.esa.int/tap-server/tap/sync','gaiadr3.gaia_source_lite')}; bad={}
def ask(url,q,n):
    t=urllib.request.urlopen(urllib.request.Request(url,data=urllib.parse.urlencode(dict(REQUEST='doQuery',LANG='ADQL',FORMAT='votable/td' if 'mast' in url else 'csv',MAXREC=1000000,QUERY=q)).encode(),headers={'User-Agent':'research-client/1.0'}),timeout=100).read().decode('latin1')
    if '<VOTABLE' in t: v=re.findall(r'<TD[^>]*?(?:/>|>([^<]*)</TD>)',t); return np.array([float(x) if x.strip() else np.nan for x in v]).reshape(-1,n)
    return np.genfromtxt(io.StringIO(t),delimiter=',',skip_header=1,ndmin=2).reshape(-1,n)
def tap(s,r0,r1,d0,d1,g):
    u,t=TAP[s]; w=f'phot_g_mean_mag<{g} AND ra>={r0:.6f} AND ra<{r1:.6f} AND dec>={d0:.6f} AND dec<{d1:.6f}'; A=ask(u,f'SELECT ra,dec,pmra,pmdec,phot_g_mean_mag FROM {t} WHERE {w}',5); n=int(ask(u,f'SELECT COUNT(*) AS n FROM {t} WHERE {w}',1)[0,0])
    if n!=len(A): raise OSError(f'{len(A)} of {n} stars')
    return A
def viz(r0,r1,d0,d1,g,host):
    q=urllib.parse.urlencode([('-source','I/355/gaiadr3'),('-out','RA_ICRS,DE_ICRS,pmRA,pmDE,Gmag'),('Gmag',f'<{g}'),('RA_ICRS',f'{r0:.6f}..{r1:.6f}'),('DE_ICRS',f'{d0:.6f}..{d1:.6f}'),('-out.max','400000')])
    t=urllib.request.urlopen(urllib.request.Request(f'https://{host}/viz-bin/asu-tsv?'+q,headers={'User-Agent':'research-client/1.0'}),timeout=100).read().decode('latin1')
    if not t.endswith('\n\n') or '\nRA_ICRS\t' not in t: raise OSError('no end mark')
    A=[]
    for l in t.split('\n'):
        x=l.split('\t')
        if len(x)==5:
            try: A.append([float(v) if v.strip() else np.nan for v in x])
            except ValueError: pass
    A=np.array(A).reshape(-1,5); return A[(A[:,0]<r1)&(A[:,1]<d1)]
W=['MAST','ESA',*gaia.HOSTS]
def box(b):
    i,(r0,r1,d0,d1,g)=b
    for n in range(12):
        s=min(W,key=lambda s:(bad.get(s,0),(W.index(s)-i)%len(W)))
        try: a=tap(s,r0,r1,d0,d1,g) if s in TAP else viz(r0,r1,d0,d1,g,s); bad[s]=bad.get(s,0)*.5; return a
        except Exception as e: bad[s]=bad.get(s,0)+1; print('  ',s,repr(e)[:90],flush=True); time.sleep(1+n)
    raise OSError('no star service')
def boxes(ra,de,w,h):
    n=int(np.ceil(h/2)); hd=h/n
    for i in range(n):
        d0=de-h/2+hd*i; c=np.cos(np.radians(min(85,max(abs(d0),abs(d0+hd))))); m=int(np.ceil(w/2)); wr=w/c/m
        for j in range(m):
            a=(ra-w/c/2+wr*j)%360; b=a+wr; yield from ([(a,b,d0,d0+hd)] if b<=360 else [(a,360.0,d0,d0+hd),(0.0,b-360,d0,d0+hd)])
def field(ra,de,w,h,g):
    for m in glob.glob(F+'/*_gaia.json'):
        r=json.load(open(m)); c=np.cos(np.radians(de))
        if r['g']>=g and abs((r['ra']-ra+180)%360-180)*c+w/2<=r['w']/2+.12 and abs(r['de']-de)+h/2<=r['h']/2+.12: print('stars from',os.path.basename(m)); A=np.load(m[:-5]+'.npy'); return A[A[:,4]<g]
    t=time.time(); B=[(i,(*b,g)) for i,b in enumerate(boxes(ra,de,w,h))]
    with ThreadPoolExecutor(4) as p: A=np.concatenate(list(p.map(box,B)))
    print(len(A),'stars in %.0f s'%(time.time()-t),{k:round(v,1) for k,v in bad.items()},flush=True); return A
