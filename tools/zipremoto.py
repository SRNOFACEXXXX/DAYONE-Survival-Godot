"""Baixa só alguns arquivos de um zip remoto grande (faixas HTTP): zipremoto.py url regex pasta"""
import sys,re,io,os,zipfile,urllib.request as U
u,rx,out=sys.argv[1:4]
class R(io.RawIOBase):
    def __init__(s): s.p=0; r=U.urlopen(U.Request(u,headers={'Range':'bytes=0-0'})); s.n=int(r.headers['Content-Range'].split('/')[1]); s.b=(0,b'')
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s,o,w=0): s.p=o if w==0 else (s.p+o if w==1 else s.n+o); return s.p
    def read(s,k=-1):
        k=min(s.n-s.p,k if k>=0 else s.n-s.p); a,d=s.b
        if not(a<=s.p and s.p+k<=a+len(d)):
            q=max(k,1<<20); d=U.urlopen(U.Request(u,headers={'Range':f'bytes={s.p}-{min(s.p+q,s.n)-1}'})).read(); a=s.p; s.b=(a,d)
        r=d[s.p-a:s.p-a+k]; s.p+=k; return r
z=zipfile.ZipFile(R()); L=z.infolist(); print(len(L),'arquivos')
if len(sys.argv)>4: print([i.filename for i in L if re.search(rx,i.filename)]); sys.exit()
for i in L:
    if re.search(rx,i.filename) and not i.is_dir(): open(os.path.join(out,os.path.basename(i.filename)),'wb').write(z.read(i)); print(os.path.basename(i.filename),i.file_size)
