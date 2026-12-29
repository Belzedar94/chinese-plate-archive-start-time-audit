import sys,json,hashlib,random; sys.path.insert(0,'D:/hunter_scratch/goal_misdated_images/run6/code'); sys.path.insert(0,'D:/hunter_scratch/goal_misdated_images/run6/final/code')
from env_sheet import E,get; from PIL import Image,ImageDraw; import table as T
O='D:/hunter_scratch/goal_misdated_images/run6/env/'; seen={r['filename'] for r in T.read('envelopes.csv')}; L=[]
Q=[p for p in T.plates() if p['site']=='BJ' and p['j'] and p['h'] is not None and p['h']<9 and p['name'] not in seen and (E.get(p['name']) or {}).get('images_envelope')]
print(len(Q),'plates after midnight with an envelope')
for tel in ('03','04'): L+=sorted((p['name'] for p in Q if p['tel']==tel),key=lambda n:hashlib.sha256(('midnight '+n).encode()).hexdigest())[:27]
random.Random(77).shuffle(L); json.dump(L,open(O+'midnight_key.json','w')); ims=[]
for i,k in enumerate(L):
    try: im=Image.open(get('envelope',E[k]['images_envelope'].split(',')[0])).convert('RGB')
    except Exception as e: print(i,'no scan'); continue
    if im.height>im.width: im=im.crop((0,int(im.height*.1),im.width,int(im.height*.62)))
    im=im.resize((620,int(im.height*620/im.width))); c=Image.new('RGB',(620,im.height+20),'white'); c.paste(im,(0,20)); ImageDraw.Draw(c).text((4,4),'CODE %02d'%i,fill='black'); ims.append(c)
for s in range(0,len(ims),9):
    q=ims[s:s+9]; rows=[q[a:a+3] for a in range(0,len(q),3)]; S=Image.new('RGB',(1860,sum(max(x.height for x in r) for r in rows)),'white'); y=0
    for r in rows:
        for j,x in enumerate(r): S.paste(x,(j*620,y))
        y+=max(x.height for x in r)
    S.save(O+'midnight%d.jpg'%(s//9),quality=80); print(s//9,S.size)
