"""Read-only ZIP path view: original bytes, no extracted compiler/run copies."""
import fnmatch,io,pathlib

class ZipTree:
 def __init__(self,archive,name=''):
  self.archive=archive;self.path=pathlib.PurePosixPath(name);self._file=None
  assert not self.path.is_absolute()and'..'not in self.path.parts and'\\'not in name and':'not in name
 def __truediv__(self,name):return ZipTree(self.archive,(self.path/pathlib.PurePosixPath(name)).as_posix())
 @property
 def name(self):return self.path.name
 @property
 def stem(self):return self.path.stem
 @property
 def parent(self):return ZipTree(self.archive,self.path.parent.as_posix())
 def __str__(self):return 'original-ZIP-member:'+self.path.as_posix()
 def read_bytes(self):return self.archive.read(self.path.as_posix())
 def read_text(self,encoding='utf-8',errors=None):
  with self.open('r',encoding=encoding,errors=errors)as f:return f.read()
 def open(self,mode='r',encoding='utf-8',errors=None,newline=None):
  assert mode in['r','rb','rt'];raw=self.archive.open(self.path.as_posix(),'r')
  return raw if'b'in mode else io.TextIOWrapper(raw,encoding=encoding,errors=errors,newline=newline)
 def glob(self,pattern):
  assert'/'not in pattern and'\\'not in pattern and'..'not in pathlib.PurePosixPath(pattern).parts
  prefix=''if str(self.path)=='.'else self.path.as_posix()+'/'
  for info in self.archive.infolist():
   if info.is_dir()or not info.filename.startswith(prefix):continue
   name=info.filename[len(prefix):]
   if'/'not in name and fnmatch.fnmatchcase(name,pattern):yield ZipTree(self.archive,info.filename)
 def _buffer(self):
  if self._file is None:self._file=io.BytesIO(self.read_bytes())
  return self._file
 # zipfile.ZipFile accepts an existing binary file object for genuine nested
 # daily checkpoints. It sees neither a fictional disk path nor altered bytes.
 def read(self,*args):return self._buffer().read(*args)
 def seek(self,*args):return self._buffer().seek(*args)
 def tell(self):return self._buffer().tell()
 def seekable(self):return True
