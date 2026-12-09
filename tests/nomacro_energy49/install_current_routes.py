"""Insert exactly three reversible current-owner arms; leave old bodies literal."""
import pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy49 import current_scope as new
from tests.nomacro_energy48 import current_scope as old
def install():
 for name in [new.FCI,new.PUB,new.RC1]:
  base=new.blob(new.BASE,name);target=ROOT/name;assert target.read_bytes().replace(b'\r\n',b'\n')==base
  if name==new.FCI:
   needle=b'if [[ -f tests/nomacro_energy48/verify.py ]]; then';assert base.count(needle)==1 and base.count(old.ARTIFACT.encode())==1;body=base.replace(needle,new.HOOK.encode()+needle,1).replace(old.ARTIFACT.encode(),new.ARTIFACT.encode()+old.ARTIFACT.encode(),1);assert body.replace(new.HOOK.encode(),b'',1).replace(new.ARTIFACT.encode(),b'',1)==base
  elif name==new.PUB:
   assert base.count(old.PUBHOOK.encode())==1;body=base.replace(old.PUBHOOK.encode(),new.PUBHOOK.encode()+old.PUBHOOK.encode(),1);assert body.replace(new.PUBHOOK.encode(),b'',1)==base
  else:
   needle=b"if Path('tests/nomacro_energy48/verify.py').is_file():";assert base.count(needle)==1;body=base.replace(needle,new.RC1HOOK.encode()+needle,1);assert body.replace(new.RC1HOOK.encode(),b'',1)==base
  target.write_bytes(body)
 print('Three current49 owner arms inserted; each complete inverse restores actual admitted7bb bytes')
if __name__=='__main__':install()
