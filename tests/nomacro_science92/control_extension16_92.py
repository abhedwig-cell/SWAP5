"""Coherent input-body/hash mutations in memory; no models or evidence writes."""
import argparse,contextlib,copy,io,json,struct,sys
from pathlib import Path,PurePosixPath
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git
from tests.nomacro_science92 import read_extension16_92 as physical
from tests.nomacro_science90.read_joint90 import checksum,joint_native
class Memory:
 def __init__(self,files,path=''):self.files=files;self.path=path
 def __truediv__(self,name):return Memory(self.files,self.path+'/'+str(name) if self.path else str(name))
 def read_bytes(self):return self.files[self.path]
 def read_text(self):return self.read_bytes().decode()
 def is_symlink(self):return False
 def is_file(self):return self.path in self.files
 def rglob(self,pattern):assert pattern=='*';return (Memory(self.files,p) for p in self.files)
 def relative_to(self,other):assert not other.path;return PurePosixPath(self.path)
def line_change(raw,key,change):
 lines=raw.decode().splitlines(keepends=True);found=False
 for i,line in enumerate(lines):
  w=line.split()
  if w and w[0]==key and not found:w=change(w);lines[i]=' '.join(w)+'\n';found=True
 assert found,key;return ''.join(lines).encode()
def double_word(w,at=1,value=None):
 x=struct.unpack('>d',bytes.fromhex(w[at]))[0];w[at]=struct.pack('>d',2*x if value is None else value).hex().upper();return w
def controls(directory,output):
 original={p.relative_to(directory).as_posix():p.read_bytes() for p in directory.rglob('*') if p.is_file()};before={p:H(v) for p,v in original.items()};rows=[]
 cases=[('duration_clock','frozen-r16','DT',lambda w:double_word(w)),('unscaled_soil_heat','frozen-r16','CALORIC_HEAT',lambda w:double_word(w)),('unscaled_incoming_SW_integral','frozen-r16','ATMOSPHERE_FORCING',lambda w:double_word(w)),('caloric_T_native_binding','frozen-r16','CALORIC_T1',lambda w:double_word(w,1,.1)),('active_ice_root_source','frozen-r16','CALORIC_SOURCE_OUT',lambda w:double_word(w,2,1e-6)),('fixed_origin_true_exterior','frozen-r16','GLOBAL_EXTERIOR1',lambda w:[w[0]]+['0000000000000000']*len(w[1:]))]
 def with_log(files,label,key,change):
  name=label+'.stdout';files[name]=line_change(files[name],key,change);build=json.loads(files['BUILD.json']);event=next(e for e in build['events'] if e['kind']==label);event['stdout_sha256']=H(files[name]);files['BUILD.json']=(json.dumps(build,indent=2)+'\n').encode()
 mutations=[]
 for name,label,key,change in cases:
  def alter(files,label=label,key=key,change=change):with_log(files,label,key,change)
  mutations.append((name,alter))
 for name,label,offset,value in [('unscaled_leaf_Q','frozen-r16',15,.1),('root_actual_donor_temperature','frozen-r16',27,.01)]:
  def alter(files,label=label,offset=offset,value=value):
   path=label+'/step1-leaf-request.bin';w=list(struct.unpack('<'+'Q'*(len(files[path])//8),files[path]));w[offset]=struct.unpack('<Q',struct.pack('<d',value))[0];files[path]=struct.pack('<'+'Q'*len(w),*w)
  mutations.append((name,alter))
 def coherent_internal_sign(files):
  path='frozen-r16/step1-accepted.bin';w=list(struct.unpack('<'+'Q'*(len(files[path])//8),files[path]));w[6]^=1<<63;w[8]^=1<<63;w[-1]=checksum(w[:-1]);files[path]=struct.pack('<'+'Q'*len(w),*w);joint_native(files[path])
  for key in ['JOINT_BOOK1','JOINT_INCREMENT']:with_log(files,'frozen-r16',key,lambda row:[row[0]]+[f'{v:016X}' for v in w[5:13]])
 mutations.append(('coherent_CRC_and_balanced_signed_internal_books',coherent_internal_sign))
 assert len(mutations)==9
 for label,alter in mutations:
  files=dict(original);alter(files);changed={p:H(v) for p,v in files.items() if v!=original[p]};assert changed
  try:
   with contextlib.redirect_stdout(io.StringIO()):physical.read(Memory(files))
  except AssertionError as error:rows.append(dict(label=label,refused=True,changed_bodies=changed,coherent_changed_stdout_event_hashes=True,actual_assertion=str(error)[:300]))
  else:raise AssertionError(('Accepted coherent physical corruption',label))
 assert before=={p.relative_to(directory).as_posix():H(p.read_bytes()) for p in directory.rglob('*') if p.is_file()}
 r=dict(status='NINE_COHERENT92_CLOCK_FORCING_STOCK_ROOT_AND_TRUE_EXTERIOR_CORRUPTIONS_REFUSED',actual_reader=git('rev-parse','HEAD').decode().strip(),optimization=json.loads(original['BUILD.json'])['optimization'],controls=rows,count=len(rows),actual_original_input_inventory_unchanged=True,Git_objects_or_source_bytes_modified=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False)
 output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(dict(status=r['status'],count=r['count'],optimization=r['optimization'])));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();controls(a.directory.resolve(),a.output.resolve())
