"""python -I tools/abre_zip.py arquivo.zip pasta : extrai (e os zips de dentro) recusando caminho fora da pasta e programas"""
import zipfile,sys,os
def ab(z,d):
    with zipfile.ZipFile(z) as f:
        for i in f.infolist():
            p=os.path.abspath(os.path.join(d,i.filename))
            if not p.startswith(os.path.abspath(d)+os.sep) or p.lower().endswith(('.exe','.bat','.cmd','.ps1','.js','.vbs','.py','.dll','.lnk')): print('RECUSADO',i.filename); continue
            f.extract(i,d)
            if not i.is_dir(): print(i.file_size,i.filename)
            if p.lower().endswith('.zip'): ab(p,p[:-4])
ab(sys.argv[1],sys.argv[2])
