from ch_load import load
from collections import Counter, defaultdict
import numpy as np, re, datetime as dt
R=load()
print(Counter(r["observat"] for r in R)); print(Counter((r["filename"][:2],r["observat"]) for r in R)); print(Counter((r["filename"][:2],r["filename"][4:6],r["tele_id"]) for r in R))
site={"SH":(121.187,31.096),"BJ":(117.577,40.396),"ZT":(118.821,32.067),"YN":(102.788,25.025),"QD":(120.32,36.07)}
def sun(jd):
    n=jd-2451545.0; L=np.radians((280.460+0.9856474*n)%360); g=np.radians((357.528+0.9856003*n)%360)
    lam=L+np.radians(1.915*np.sin(g)+0.020*np.sin(2*g)); e=np.radians(23.439-4e-7*n)
    return np.degrees(np.arctan2(np.cos(e)*np.sin(lam),np.cos(lam)))%360, np.degrees(np.arcsin(np.sin(e)*np.sin(lam)))
def gmst(jd): return (280.46061837+360.98564736629*(jd-2451545.0))%360
def alt(jd,lon,lat,ra,de):
    H=np.radians(gmst(jd)+lon-ra); la=np.radians(lat); d=np.radians(de)
    return np.degrees(np.arcsin(np.sin(la)*np.sin(d)+np.cos(la)*np.cos(d)*np.cos(H)))
def jd0(s):
    y,m,d=map(int,s.split("-")); return dt.date(y,m,d).toordinal()+1721424.5
def lst2ut(j0,lst,lon,near):
    # sidereal hour -> UT nearest to local evening date noon..noon
    g0=gmst(j0); ut=((lst*15-lon-g0)%360)/360.98564736629
    return j0+ut
rows=[];bad=Counter()
for r in R:
    c=r["filename"][:2]
    if c not in site: bad["site"]+=1; continue
    m=re.match(r"^(\d{4}-\d\d-\d\d)$",r["date_o"]); t=re.match(r"^(\d+):(\d+):(\d+(\.\d+)?)$",r["start_o"])
    if not m or not t: bad["nodate" if not m else "notime"]+=1; continue
    try: j=jd0(r["date_o"])
    except ValueError: bad["impossible date "+r["date_o"]]+=1; continue
    h=int(t[1])+int(t[2])/60+float(t[3])/3600
    e=re.match(r"^([\d.]+)m$",r["exp_o"]); ex=float(e[1]) if e else 0
    try: ra,de=float(r["crval1"]),float(r["crval2"])
    except: bad["nowcs"]+=1; continue
    rows.append((r,c,r["filename"][4:6],j,h,ex,ra,de))
print(len(rows),bad)
def ok(jd,c,ra,de):
    lon,lat=site[c]; sra,sde=sun(jd); return alt(jd,lon,lat,sra,sde), alt(jd,lon,lat,ra,de)
hyp={}
def H(name):
    def d(f): hyp[name]=f; return f
    return d
hyp["BT civil"]=lambda j,h,c:j+(h-8)/24
hyp["BT evening"]=lambda j,h,c:j+(h-8+(24 if h<12 else 0))/24
hyp["UT"]=lambda j,h,c:j+h/24
hyp["12h evening"]=lambda j,h,c:j+((h if h>=12 else h+12)-8)/24
hyp["LST evening"]=lambda j,h,c:(lambda u:u)(lst2ut(j+4/24,h,site[c][0],0) if False else j+4/24+((h*15-site[c][0]-gmst(j+4/24))%360)/360.98564736629)
hyp["DST evening"]=lambda j,h,c:j+(h-9+(24 if h<12 else 0))/24
G=defaultdict(list)
for x in rows: G[(x[1],x[2])].append(x)
for k in sorted(G):
    if len(G[k])<30: continue
    print("==",k,len(G[k]),"hours",[sum(1 for x in G[k] if int(x[4])==q) for q in range(0,26)])
    for n,f in hyp.items():
        g=0;s=0;a=0
        for x in G[k]:
            jd=f(x[3],x[4],x[1])+x[5]/2/1440; sa,ta=ok(jd,x[1],x[6],x[7]); s+=sa<-8; a+=ta>12; g+=(sa<-8 and ta>12)
        N=len(G[k]); print("   %-12s possible %.3f  dark %.3f  up %.3f"%(n,g/N,s/N,a/N))
