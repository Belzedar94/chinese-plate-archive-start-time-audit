"""Blind sample of envelopes: sheets with code numbers only. The key goes to a file that is not looked at before the readings are hashed."""
import sys,re,json,random; sys.path.insert(0,'D:/hunter_scratch/goal_misdated_images/run6/code'); from env_sheet import E,get; from PIL import Image,ImageDraw
t=lambda r:bool(re.match(r'^\d+:\d+',r['images_start_o'] or '')) and bool(r['images_envelope']); dst={'1986':('05-04','09-14'),'1987':('04-12','09-13'),'1988':('04-10','09-11'),'1989':('04-16','09-17'),'1990':('04-15','09-16'),'1991':('04-14','09-15')}
summer=lambda r:r['images_date_o'][:4] in dst and dst[r['images_date_o'][:4]][0]<=r['images_date_o'][5:]<=dst[r['images_date_o'][:4]][1]
G={'SHold':(5,lambda k,r:re.match(r'^SH[56].01(G|CL)',k)),'SHnew':(7,lambda k,r:re.match(r'^SH[89].0[12]',k)),'SHV':(3,lambda k,r:re.match(r'^SH[67].01V',k)),'BJ':(11,lambda k,r:k[:2]=='BJ' and not summer(r)),'BJsummer':(8,lambda k,r:k[:2]=='BJ' and summer(r)),'YN':(8,lambda k,r:k[:2]=='YN'),'ZT':(8,lambda k,r:re.match(r'^ZT..09I',k)),'QD':(6,lambda k,r:k[:2]=='QD')}
R=random.Random(20261228); L=[]
for g,(n,f) in G.items():
    c=sorted(k for k,r in E.items() if t(r) and f(k,r)); R.shuffle(c); L+=[(g,k) for k in c[:n]]; print(g,len(c))
R.shuffle(L); json.dump(L,open('D:/hunter_scratch/goal_misdated_images/run6/env/key.json','w')); ims=[]
for i,(g,k) in enumerate(L):
    try: im=Image.open(get('envelope',E[k]['images_envelope'].split(',')[0])).convert('RGB')
    except Exception as e: print(i,'no scan'); continue
    if im.height>im.width: im=im.crop((0,0,im.width,int(im.height*.72)))
    im=im.resize((620,int(im.height*620/im.width))); c=Image.new('RGB',(620,im.height+20),'white'); c.paste(im,(0,20)); ImageDraw.Draw(c).text((4,4),'CODE %02d'%i,fill='black'); ims.append(c)
for s in range(0,len(ims),9):
    q=ims[s:s+9]; rows=[q[a:a+3] for a in range(0,len(q),3)]; S=Image.new('RGB',(1860,sum(max(x.height for x in r) for r in rows)),'white'); y=0
    for r in rows:
        for j,x in enumerate(r): S.paste(x,(j*620,y))
        y+=max(x.height for x in r)
    S.save('D:/hunter_scratch/goal_misdated_images/run6/env/sheet%d.jpg'%(s//9),quality=82); print(s//9,S.size)
