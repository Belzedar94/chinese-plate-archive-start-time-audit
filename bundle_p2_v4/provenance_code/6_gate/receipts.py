"""gate3/ and web2/ -> final/receipts/pages.csv and searches.csv"""
import csv,json,hashlib,os,re,datetime as dt
B='D:/hunter_scratch/goal_misdated_images/run6/'; W=re.compile(r'100742|103032|china[ -]?vo|nadc|legacyplate|chinese (plate|astronomical plate)|china astronomical plate|xinglong|purple mountain|zijinshan|sheshan|zo-?s[eè]|qingdao|START_O',re.I)
R=list(csv.reader(open(B+'gate3/pages.csv',encoding='utf8')))
for f,u in (('20251208154507.html','https://nadc.china-vo.org/article/20251208154507'),('20240319110129.html','https://nadc.china-vo.org/article/20240319110129'),('raa.pdf','https://www.raa-journal.org/issues/all/2024/v24n5/202405/P020240523544807767403.pdf')):
    b=open(B+'web2/'+f,'rb').read(); t=dt.datetime.fromtimestamp(os.path.getmtime(B+'web2/'+f),dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    R.append([u,t,len(b),hashlib.sha256(b).hexdigest(),sum(bool(W.search(l)) for l in b.decode('utf8','replace').split('\n'))])
csv.writer(open(B+'final/receipts/pages.csv','w',newline='',encoding='ascii'),lineterminator='\n').writerows(R)
S=[['where','words','searched_utc','hits_read','earlier_reports','remark']]
for w,q,t,n,z,r in json.load(open(B+'gate3/searches.json')): S.append([w,q,t,n,z,r])
Z='two papers on the archive, papers on other archives. None speaks of the clock of these plates'
for q,t,n,r in (('China-VO digitized astronomical photographic plates database Shanghai Astronomical Observatory released single-exposure images observation time catalog 2024 2025','2026-12-28T10:53:10Z',10,'papers and pages of the archive itself'),
 ('Chinese digitized astronomical plates observation time error Beijing time UT sidereal time FITS header TIMESYS correction Shanghai plate archive legacy plates NADC','2026-12-28T10:55:00Z',10,Z),
 ('in Chinese: astronomical plates, digitization, observing time, Beijing time, universal time, sidereal time, error, plate library, START_O, TIMESYS, Shanghai Observatory, Purple Mountain Observatory','2026-12-28T11:51:06Z',9,'release notes. None names a clock'),
 ('Chinese astronomical plates digitized archive observation time errors "Beijing time" UT sidereal time plate archive NADC 100742 asteroid light time correction','2026-12-28T11:51:07Z',10,Z),
 ('hour angle or observation time of a photographic plate from differential refraction astrometric distortion determine time of old plates blind dating','2026-12-28T11:51:08Z',10,'no earlier use of refraction as a clock for an archive found. This proves nothing'),
 ('China astronomical plates digitized archive START_O "Beijing time" wrong observation time universal time error','2026-12-28T14:21:17Z',9,Z),
 ('in Chinese: Chinese astronomical plates, digitization, observing time, Beijing time, universal time, error, plate database','2026-12-28T14:21:17Z',9,'release notes and the usage guide of the archive. None names a clock'),
 ('Purple Mountain Observatory photographic plates digitized recorded time middle of exposure not start asteroid positions correction','2026-12-28T14:21:18Z',9,'nothing on start or middle'),
 ('in Chinese: astronomical plates, Purple Mountain Observatory, Xinglong, Schmidt, filter, wrong record, middle of the exposure, digitization, star catalogue','2026-12-28T14:21:18Z',9,'nothing on wrong filters or on the middle of the exposure'),
 ('"Ulugh Beg Astronomical Institute" digitized plates FITS header TIMESYS UT DATE_B1 exposure Shanghai Astronomical Observatory arXiv','2026-12-28T14:22:00Z',10,'the sister archive of Uzbek plates, scanned by the same laboratory, uses the same header and names UT (MNRAS 547, stag335, Table A1)'),
 ('Chinese digitized plates light curves dataset 103032 "exposure start" time system UT Beijing time offset 8 hours variable stars Shang','2026-12-28T14:22:01Z',9,'papers and pages of the two releases. None names a clock'),
 ('China astronomical plates digitized archive START_O middle of exposure Beijing time error corrected observation times','2026-12-28T16:21:30Z',10,'papers and pages of the archive itself, papers on other archives. None speaks of the clock or the middle on these plates'),
 ('in Chinese: Chinese astronomical plates, digitization, observing time, Beijing time, universal time, middle of the exposure, error, Purple Mountain Observatory, Xinglong, plate database','2026-12-28T16:21:30Z',9,'release notes and the usage guide of the archive. None names a clock or the middle'),
 ('in Chinese: Xinglong 60/90 Schmidt photographic plates, digitization, start of exposure, Beijing time, conversion, universal time, Shanghai Observatory','2026-12-28T14:22:02Z',10,'nothing on the clock of the plates')): S.append(['Web search',q,t,n,0,r])
csv.writer(open(B+'final/receipts/searches.csv','w',newline='',encoding='ascii'),lineterminator='\n').writerows(S); print(len(R)-1,len(S)-1)
