import sys,os,json,time,hashlib,urllib.request,urllib.parse,multiprocessing as mp,random
sys.path.insert(0,"D:/hunter_scratch/goal_misdated_images/run6/code")
import numpy as np, pmfit
OUT="D:/hunter_scratch/goal_misdated_images/run6/china/census.jsonl"
U="https://nadc.china-vo.org/data/data/legacyplate-image/file?path=scan&ext=out&id="; U2="https://casdc.china-vo.org/archive/China-Astronomical-Plates/out/"
ST="D:/hunter_scratch/goal_misdated_images/run6/china/stars/"
def get(n):
    for k in range(6):
        try:
            u=U+urllib.parse.quote(n,safe="") if k%3!=2 else U2+urllib.parse.quote(n,safe="")+".out"
            b=urllib.request.urlopen(urllib.request.Request(u,headers={"user-agent":"generic-client/1.0"}),timeout=180).read()
            if b[:1]==b"#" or b"NUMBER" in b[:200]: return b
            if b"cannot find resource" in b[:200000]: 
                if k>2: return None
        except Exception as e: err=repr(e)
        time.sleep(3*(k+1))
    return None
def one(n):
    t=time.time(); b=get(n); t1=time.time()
    if b is None: return dict(name=n,fail="download")
    d=dict(name=n,size=len(b),sha256=hashlib.sha256(b).hexdigest())
    try:
        L=[l for l in b.split(b"\n") if l and not l.lstrip().startswith(b"#")]; d["rows"]=len(L)
        if len(L)>70000: L=L[::len(L)//35000]
        A=pmfit.parse(b"\n".join(L)); del L,b
        if len(A)>=30:
            g=A[(A[:,8]<8)&(A[:,3]<90)&(A[:,19]>0)&(A[:,19]<30)]; i=np.arange(len(g)) if len(g)<=6000 else np.sort(np.random.default_rng(1).permutation(len(g))[:6000]); q=g[i]
            np.savez_compressed(ST+n+".npz",pos=q[:,[1,2,13,14]].astype("f8"),rest=q[:,[3,8,9,6,7,15,16,19,20,21]].astype("f4"),nall=len(g))
        if len(A)<30: d["fail"]="few"; return d
        r=pmfit.pmdate(A)
        if r: d.update(r)
        r2=pmfit.pmdate(A,order=2)
        if r2: d["epoch2"]=r2["epoch"]; d["err2"]=r2["err"]
        mx,my=np.median(A[:,1]),np.median(A[:,2]); Q=[]
        for sx in (0,1):
            for sy in (0,1):
                S=A[((A[:,1]>mx)==sx)&((A[:,2]>my)==sy)]
                q=pmfit.pmdate(S,maxn=8000,order=2) if len(S)>=400 else None
                Q.append([round(q["epoch"],3),round(q["err"],3),q["n"]] if q else None)
        d["quarters"]=Q
        c=pmfit.colour(A)
        if c: d.update(c)
        if len(A)>2000:
            c1=pmfit.colour(A[A[:,1]<=mx]); c2=pmfit.colour(A[A[:,1]>mx]); d["k_halves"]=[c1 and c1["k"],c2 and c2["k"]]
    except Exception as e: d["fail"]=repr(e)[:200]
    d["t"]=[round(t1-t,1),round(time.time()-t1,1)]
    return d
if __name__=="__main__":
    names=[l.strip() for l in open(sys.argv[1],encoding="utf8") if l.strip()]; W=int(sys.argv[2])
    done=set()
    if os.path.exists(OUT):
        for l in open(OUT,encoding="utf8"):
            try: j=json.loads(l)
            except: continue
            if j.get("fail")!="download": done.add(j["name"])
    todo=[n for n in names if n not in done]; print(len(names),"to do",len(todo),flush=True); t0=time.time(); s=0
    with mp.Pool(W,maxtasksperchild=60) as p, open(OUT,"a",encoding="utf8") as o:
        for i,d in enumerate(p.imap_unordered(one,todo)):
            o.write(json.dumps(d,default=float)+"\n"); o.flush(); s+=d.get("size",0)
            if i%50==49: print(i+1,round(s/1e9,2),"GB",round((time.time()-t0)/60,1),"min",flush=True)
