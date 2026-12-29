"""Read genuine complete native bytes and original sequential Snow records."""
import hashlib,json,pathlib,struct,zipfile
from tests.nomacro_energy50.native_words_primary_v2 import owner
H=lambda b:hashlib.sha256(b).hexdigest()
def native_body(body):
 assert body[:8]==b'S5EW5002'and body.count(b'S5PS5002')==1
 nodes,clock,old_step,canopy=struct.unpack_from('<iddd',body,8);offset=body.index(b'S5PS5002')
 days,origin,count=struct.unpack_from('<idi',body,offset-16);payload=body[offset:];assert len(payload)==8*count
 state=owner(payload);assert state['n']==nodes and state['clock']==clock==origin+days
 return dict(state,days=days,origin_clock=origin,payload=payload,original_macro_clock=clock,original_old_step=old_step,original_canopy_stock=canopy)
def original_end(body,n):
 rows=[];at=0
 while at<len(body):
  size=struct.unpack_from('<I',body,at)[0];r=body[at+4:at+4+size];assert len(r)==size and struct.unpack_from('<I',body,at+4+size)[0]==size;rows.append(r);at+=size+8
 assert at==len(body)and len(rows)==18
 integer=lambda i:struct.unpack('<i',rows[i])[0]
 double=lambda i:struct.unpack('<d',rows[i])[0]
 assert [integer(i)for i in [0,1,2,5,8,10,11,13,14,16,17]]==[1,0,n,1,1,0,1,0,1,0,0]
 assert len(rows[3])==len(rows[12])==8*n and double(4)==0
 return dict(n=n,ssnow=double(6),slw=double(7),temperature=list(struct.unpack('<'+'d'*n,rows[12])),original_records=len(rows),all_original_record_markers_valid=True)
def checkpoint(path):
 with zipfile.ZipFile(path)as z:
  assert z.testzip()is None;mf=json.loads(z.read('checkpoint.json'))
  for name,pin in mf['files'].items():assert H(z.read(name))==pin
  state=native_body(z.read('macro.bin'));state['original_end']=original_end(z.read('result.end'),state['n']);return state
