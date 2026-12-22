import io,urllib.request,zipfile,sys
U='https://zenodo.org/records/4916302/files/CSD.zip'
class R(io.RawIOBase):
    def __init__(s):
        s.p=0; r=urllib.request.urlopen(urllib.request.Request(U,headers={'Range':'bytes=0-0'}),timeout=60); s.n=int(r.headers['Content-Range'].split('/')[1])
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s,o,w=0): s.p={0:o,1:s.p+o,2:s.n+o}[w]; return s.p
    def read(s,k=-1):
        if k<0:k=s.n-s.p
        if k==0:return b''
        b=urllib.request.urlopen(urllib.request.Request(U,headers={'Range':f'bytes={s.p}-{min(s.n,s.p+k)-1}'}),timeout=120).read(); s.p+=len(b); return b
z=zipfile.ZipFile(R())
names=[i for i in z.infolist() if not i.filename.startswith('__') and not i.is_dir()]
if len(sys.argv)==1:
    from collections import Counter
    print(Counter((i.filename.rsplit('/',1)[0],i.filename[-4:]) for i in names))
import os
F=[i for i in names if '..' not in i.filename and ('/csv/' in i.filename or i.filename.endswith(('.md','README','.mid'))) and not os.path.exists('assets/csd/x/'+i.filename)]
import zlib,struct,time
def g(i):
    o='assets/csd/x/'+i.filename
    for k in range(5):
        try:
            a=i.header_offset
            b=urllib.request.urlopen(urllib.request.Request(U,headers={'Range':f'bytes={a}-{a+i.compress_size+600}'}),timeout=60).read()
            n,e=struct.unpack('<HH',b[26:30]); d=b[30+n+e:30+n+e+i.compress_size]
            d=zlib.decompress(d,-15) if i.compress_type==8 else d
            os.makedirs(os.path.dirname(o),exist_ok=True); open(o,'wb').write(d); return
        except Exception as x: print(i.filename,x,flush=True); time.sleep(10*(k+1))
for i in F: g(i)
