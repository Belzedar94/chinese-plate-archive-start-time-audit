"""New envelope readings -> final/data/envelopes.csv (the first 78 rows stay as they are)"""
import csv,json,hashlib,datetime as dt,os; B='D:/hunter_scratch/goal_misdated_images/run6/'; R5='RUN_05/protocol/'
import sys; sys.path.insert(0,B+'code'); from env_sheet import E,get
f=B+'final/data/envelopes.csv'; L=list(csv.DictReader(open(f,encoding='utf8'))); N={k for k in (r['filename'] for r in L) if any(r['filename']==k and r['reading'][:5]=='later' and ('103a-' in r['note'] or 'II a-O' in r['note'] or 'GG14' in r['note'] or 'only emulsion' in r['note']) for r in L)}|{'BJ8203SD1454001','BJ8203SD1455001','BJ8203SD1456001','BJ8203SD1457001','BJ8303SD1854001','BJ8303SD1855001','BJ8104DA2923001','BJ7904DA2093001','BJ8504DA4138001','YN8105249001','BJ7404DA1119001'}; L=[r for r in L if r['reading']!='blind, after midnight' and not (r['filename'] in N and r['reading'][:5]=='later')]; have={r['envelope_id'] for r in L}
P={r['filename']:r for r in csv.DictReader(open(B+'final/data/plates.csv',encoding='utf8'))}
def add(kind,n,d,s,e,clock,note):
    i=E[n]['images_envelope'].split(',')[0]; p=P.get(n)
    L.append(dict(reading=kind,filename=n,plate=p['cd_pla'] if p else '',archive_date=p['date_o'] if p else '',archive_START_O=p['start_o'] if p else '',written_date=d,written_start=s,written_end=e,written_clock=clock,note=note,envelope_id=i,image_sha256=hashlib.sha256(open(get('envelope',i),'rb').read()).hexdigest()))
night=lambda m:(lambda a,b:a.isoformat()+('/%02d'%b.day if a.month==b.month else '/%02d-%02d'%(b.month,b.day)))(dt.date.fromisoformat(m)-dt.timedelta(1),dt.date.fromisoformat(m))
K=json.load(open(B+'env/midnight_key.json'))
for r in csv.DictReader(open(R5+'midnight_readings.csv')): add('blind, after midnight',K[int(r['code'])],night(r['morning_date']),r['written_start'],'','','' if r['written_start'] else 'hour not on the sheet')
Z='later, archive value in sight'
for n,d,s,e,t in (('BJ8203SD1454001','1982-02-24/25','20:38:00','20:43:00','DA237, 7h35m +17d49m, 103a-O with GG13, 5 min'),('BJ8203SD1455001','1982-02-24/25','20:47:00','20:52:00','OI 090.4, 7h54m +10d04m, 103a-O with GG13, 5 min'),('BJ8203SD1456001','1982-02-24/25','21:21:00','21:26:00','OJ 049, 8h29m +4d40m, 103a-O with GG13, 5 min'),
    ('BJ8203SD1457001','1982-02-24/25','21:43:00','21:48:00','no object, 8h46m +51d19m, 103a-O with GG13, 5 min'),('BJ8303SD1854001','1983-06-05/06','23:28:00','23:43:00','339+88Degree1, 12h55m +26d04m, 103a-D with GG11, 15 min'),('BJ8303SD1855001','1983-06-06/07','21:20:00','21:30:00','no object, 13h08m +32d36m, 103a-D with GG14, 10 min'),
    ('BJ8104DA2923001','1981-06-03/04','21:40:45','22:10:45','M3, 13h42m +28d38m, 103a-O, 30 min'),('BJ7904DA2093001','1979-10-29/30','00:36:30','00:51:30','TT Ari, 103a-O without filter, 15 min'),('BJ8504DA4138001','1985-09-23/24','00:53:00','01:03:00','TT Ari, II a-O, 10 min'),
    ('YN8105249001','1981-03-02/03','02:52:58','03:02:58','M53, flagged by star motions, the envelope repeats the recorded date'),('BJ7404DA1119001','1974-06-25/26','','','M6, flagged by star motions, the envelope repeats the recorded date')): add(Z,n,d,s,e,'',t)
FL={}
for i in (894,895,896,897,898,899,900,901,902,903,904,905): FL['BJ8003SD%d001'%i]='103a-O with GG13'
for i in (1721,1722,1726,1727,1729,1730,1732,1733,1734,1735,1736): FL['BJ8303SD%d001'%i]='103a-O with GG13'
FL.update({'BJ8103SD1731001':'103a-O with GG13, year written like 81 or 83','BJ8003SD947001':'103a-O with GG13','BJ8003SD948001':'103a-O with GG13','BJ8003SD875001':'103a-O with GG13, 5 min','BJ8003SD876001':'103a-O with UG2, 15 min','BJ8003SD877001':'103a-O with UG2, 20 min','BJ8003SD878001':'103a-D with GG11, 30 min','BJ7903SD629001':'103a-D with GG11, 15 min','BJ7903SD630001':'103a-O with GG13, 10 min','BJ8603SD2854001':'II a-O with GG13, 10 min','BJ8603SD2855001':'103a-D with GG14, 5 min',
  'BJ8203SD1642001':'103a-O with GG13, 10 min, object with a B','BJ8204DA1643001':'GG14, 15 min, object with a V','BJ8203SD1649001':'103a-O with GG13, marked B-2','BJ8103SD1283001':'103a-O with GG13','BJ8103SD1294001':'103a-O with UG2','BJ8003SD781001':'103a-O with UG2','BJ8203SD1600001':'103a-O, no filter written','BJ8203SD1608001':'103a-O with UG2, marked U','BJ8403SD2234001':'103a-O with GG13','BJ8503SD2413001':'II a-O with UG2, remark: focus wrong or bad seeing','BJ8103SD1376001':'103a-O with GG13'})
for r in L:
    if r['filename']=='BJ8303SD1728001': r['note']='103a-O with GG13 (this note with the archive value in sight)'
C_={r['filename'] for r in L}
for n,t in FL.items():
    if n not in C_:
        add(Z,n,'','','','',t+'; only emulsion, filter and exposure noted')
w=csv.DictWriter(open(f,'w',newline='',encoding='utf8'),list(L[0]),lineterminator='\n'); w.writeheader(); w.writerows(L); print(len(L)); ids=[r['envelope_id'] for r in L]; print(len(ids)-len(set(ids)),'doubled')
