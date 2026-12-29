"""Read exact retained Git bodies in one bounded batch; never infer a PASS."""
import hashlib,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()

def git(*args,body=None):return subprocess.check_output(['git',*args],cwd=ROOT,input=body)

def blobs(ref,paths):
    paths=list(paths);assert len(paths)==len(set(paths))
    assert all('\n' not in p and '\r' not in p for p in paths)
    raw=git('cat-file','--batch',body=('\n'.join(ref+':'+p for p in paths)+'\n').encode())
    stream=io.BytesIO(raw);result={}
    for path in paths:
        header=stream.readline().split();assert len(header)==3 and header[1]==b'blob',(ref,path,header)
        value=stream.read(int(header[2]));assert len(value)==int(header[2]) and stream.read(1)==b'\n'
        result[path]=value
    assert not stream.read();return result

class RetainedArchive:
    def __init__(self,pin):
        self.pin=pin;self.archives={};self.original=self.archive(pin['data'],pin['path'],pin['sha256'])
        self.manifest=json.loads(self.original.read('MANIFEST.json'))
        self.read_rows={}
    def archive(self,data,path,sha):
        key=(data,path,sha)
        if key not in self.archives:
            raw=git('show',data+':'+path);assert H(raw)==sha
            z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
            self.archives[key]=z
        return self.archives[key]
    def read(self,name):
        row=self.manifest['files'][name]
        archive=self.archive(row['retained_data'],row['retained_archive'],row['retained_archive_sha256']) if 'retained_data' in row else self.original
        value=archive.read(row['member']);assert len(value)==row['bytes'] and H(value)==row['sha256']
        self.read_rows[name]=row;return value
