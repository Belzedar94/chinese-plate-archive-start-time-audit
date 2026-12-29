"""Stream one plate of the Chinese archive, average blocks of pixels on the fly, keep only the small picture and the header. usage: fetch_cn.py NAME OUT.npz SCALE_ARCSEC"""
import sys,json,time,re,urllib.request,urllib.parse,numpy as np
def cards(b):
    H={}
    for i in range(0,len(b)-79,80):
        c=b[i:i+80].decode('latin1')
        if c.startswith('END     '): return H,i+80
        if c[8:10]=='= ':
            v=c[10:]
            if v.lstrip().startswith("'"): v=v.lstrip()[1:].split("'")[0].strip()
            else:
                v=v.split('/')[0].strip()
                try: v=float(v) if '.' in v or 'E' in v else int(v)
                except ValueError: pass
            H.setdefault(c[:8].strip(),v)
    return None,0
def main(n,out,scale):
    u='https://nadc.china-vo.org/data/data/legacyplate-image/file?path=scan&ext=fits&id='+urllib.parse.quote(n,safe='')
    for t in range(5):
        t0=time.time()
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'generic-client/1.0'}),timeout=240); b=b''; H=None
            while H is None and len(b)<200000: b+=r.read(28800); H,k=cards(b)
            assert H and H['BITPIX']==16,'header'; off=-(-k//2880)*2880; nx,ny=H['NAXIS1'],H['NAXIS2']; px=3600*np.hypot(H['CD1_1'],H['CD2_1']); q=max(1,int(round(scale/px))); rows,mx=ny//q,nx//q; I=np.empty((rows,mx),'f4'); buf=bytearray(b[off:]); need=2*nx*q; bz=float(H.get('BZERO',0) or 0)
            for j in range(rows):
                while len(buf)<need:
                    x=r.read(1<<20)
                    if not x: raise OSError('short at row %d of %d'%(j,rows))
                    buf+=x
                a=np.frombuffer(bytes(buf[:need]),'>i2').astype('i4').reshape(q,nx)[:,:mx*q]; del buf[:need]; I[j]=a.reshape(q,mx,q).mean((0,2))+bz
            np.savez(out,I=I,b=q,y0=0,H=json.dumps(H)); print(n,'px %.3f bin %d'%(px,q),I.shape,'%.0f s'%(time.time()-t0),'min %.0f med %.0f max %.0f'%(I.min(),np.median(I),I.max()),'BZERO',bz,flush=True); return
        except Exception as e: print(n,'retry',repr(e)[:100],flush=True); time.sleep(15)
    raise SystemExit('no scan '+n)
if __name__=='__main__': main(sys.argv[1],sys.argv[2],float(sys.argv[3]))
