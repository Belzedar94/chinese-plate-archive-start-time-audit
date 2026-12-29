import urllib.request,urllib.parse,sys
q='SELECT Source,RA_ICRS,DE_ICRS,Class,Gmagavg,AmpG,Pf,e_Pf,EpochG,R21G,R31G,phi21G,phi31G FROM "I/358/vrrlyr"'
def go(q,out,url='https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync'):
    d=urllib.parse.urlencode(dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',MAXREC=300000,QUERY=q)).encode()
    b=urllib.request.urlopen(urllib.request.Request(url,data=d,headers={'user-agent':'generic-client/1.0'}),timeout=100).read(); open(out,'wb').write(b); print(len(b),b[:700].decode())
go('SELECT TOP 3 * FROM "I/358/vrrlyr"','rr/probe.csv')
