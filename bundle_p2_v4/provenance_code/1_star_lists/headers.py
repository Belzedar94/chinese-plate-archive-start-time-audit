import urllib.request,urllib.parse,sys
out=[]
for n in ('BJ8603SD2776001','ZT6509SN187001','SH8701V87001001','SH9001V90010001','YN8405878001'):
    u='https://nadc.china-vo.org/data/data/legacyplate-image/file?path=scan&ext=fits&id='+urllib.parse.quote(n)
    r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'generic-client/1.0'}),timeout=120); b=b''
    while b'END      ' not in b and len(b)<120000: b+=r.read(2880)
    r.close(); C=[b[i:i+80].decode('latin1').rstrip() for i in range(0,len(b)-79,80)]
    k=[c for c in C if c.split('=')[0].strip() in ('OBSERVAT','TELE_ID','CD_PLA','OBJECT','DATE_O','START_O','STOP_O','EXP_O','TIMESYS','DATE-OBS','JD','LST','ST','UT','MJD-OBS','EXP_NUM','NUMEXP','TIME_O','EQUINOX','TZ','DATE_ORG','FILENAME') or 'time' in c.lower()]
    out.append('Plate '+n+'\n'+'\n'.join(k)); print(out[-1],len(C),flush=True)
open('final/receipts/header_excerpts.txt','w',encoding='utf8',newline='').write('Lines about date and time in the headers of five scans, copied on 28 December 2026 from\nhttps://nadc.china-vo.org/data/data/legacyplate-image/file?path=scan&ext=fits&id=NAME\n\n'+'\n\n'.join(out)+'\n')
