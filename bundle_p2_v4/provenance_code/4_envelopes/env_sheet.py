import csv,sys,os,urllib.request,random
from PIL import Image, ImageDraw
D="D:/hunter_scratch/goal_misdated_images/run6/china/"
E={r["images_filename"]:r for r in csv.DictReader(open(D+"edr.csv",encoding="utf8"))}
def get(kind,i):
    f=D+f"anc/{kind}_{i}.jpg"
    if not os.path.exists(f):
        u=f"https://nadc.china-vo.org/data/data/legacyplateedr/file?path={kind}&ext=jpg&id={i}"
        b=urllib.request.urlopen(urllib.request.Request(u,headers={"user-agent":"generic-client/1.0"}),timeout=90).read(); open(f,"wb").write(b)
    return f
def sheet(names,out,cols=3,w=640,crop=0.62,kinds=("envelope",)):
    ims=[]
    for n in names:
        for k in kinds:
            v=E.get(n,{}).get("images_"+k,"")
            for i in [x for x in v.split(",") if x][:1]:
                try: im=Image.open(get(k,i)).convert("RGB")
                except Exception as e: print(n,k,i,repr(e)[:80]); continue
                im=im.crop((0,0,im.width,int(im.height*crop))) if im.height>im.width else im
                im=im.resize((w,int(im.height*w/im.width)))
                r=E[n]; c=Image.new("RGB",(w,im.height+22),"white"); c.paste(im,(0,22)); ImageDraw.Draw(c).text((4,4),f"{n} {k}{i} | {r['images_date_o']} {r['images_start_o']} {r['images_exp_o']} {r['images_filter_o']}",fill="black"); ims.append(c)
    if not ims: print("none"); return
    rows=[ims[i:i+cols] for i in range(0,len(ims),cols)]; H=sum(max(x.height for x in r) for r in rows)
    S=Image.new("RGB",(w*cols,H),"white"); y=0
    for r in rows:
        for j,x in enumerate(r): S.paste(x,(j*w,y))
        y+=max(x.height for x in r)
    S.save(out,quality=80); print(out,S.size,len(ims))
if __name__=="__main__":
    pref,n,out=sys.argv[1],int(sys.argv[2]),sys.argv[3]; seed=int(sys.argv[4]) if len(sys.argv)>4 else 1; kinds=sys.argv[5].split(",") if len(sys.argv)>5 else ("envelope",)
    import re
    L=[k for k,r in E.items() if re.match(pref,k) and any(r["images_"+q] for q in kinds) and r["images_start_o"]]; L.sort(); print(len(L)); random.Random(seed).shuffle(L); sheet(sorted(L[:n]),out,kinds=kinds)
