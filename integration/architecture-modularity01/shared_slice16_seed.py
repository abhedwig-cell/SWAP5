"""TEST ONLY: lossless014->016 root representation seed, never restart admission.

Requires a successful actual old-reader full-private equality observer first.
No BUILD, input, receipt identity or checkpoint.json bytes are rewritten.
"""
import argparse,hashlib,json,re,struct,zipfile
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
FIXED={'hroot','mflux','mroot','qpotrot','qredwet','qreddry','qredsol','qredfrs','qredrwu'}
HEAPS={'alpwet','alpsol','alpfrs','alpdry','alptot'}
SCALARS={'qrosum','qredwetsum','qreddrysum','qredsolsum','qredfrssum','alpwetnoddrz','alpdrynodrtz'}
def transform_root(raw,fields,n,macp):
 assert 1<=n<=macp
 assert {f['name']for f in fields}==FIXED|HEAPS|SCALARS and len(fields)==21
 offset=0;parts=[struct.pack('<i',n)];checks={}
 def take(size):
  nonlocal offset
  assert 0<=size<=len(raw)-offset,'truncated original root field'
  result=raw[offset:offset+size];offset+=size;return result
 for field in fields:
  name=field['name']
  if name in HEAPS:
   assert field['allocatable']and field['rank']==1
   flag=take(4);assert flag in (b'\0'*4,b'\1\0\0\0')
   value=flag
   if flag!=b'\0'*4:
    bounds=take(8);lo,hi=struct.unpack('<ii',bounds)
    count=max(0,hi-lo+1);assert count<=1000000
    value+=bounds+take(8*count)
   parts.append(value);checks[name]=dict(role='unchanged_allocator_record',sha256=H(value))
  elif name in SCALARS:
   assert not field['allocatable']and field['rank']==0
   value=take(8);parts.append(value);checks[name]=dict(role='unchanged_scalar',sha256=H(value))
  else:
   assert not field['allocatable']and field['rank']==1
   value=take(8*macp);active=value[:8*n];tail=value[8*n:]
   assert tail==bytes(len(tail)),('omitted tail not exact positive zero',name)
   parts.append(b'\1\0\0\0'+struct.pack('<ii',1,n)+active)
   checks[name]=dict(active_sha256=H(active),tail_sha256=H(tail),tail_bytes=len(tail),tail_positive_zero_bits=True)
 assert offset==len(raw),'original measured root span differs from declared21fields'
 return b''.join(parts),checks
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for key in ('old-bindings','old-probe','old-bundle','new-bundle','seed','output'):p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--macp',type=int,required=True,help='explicit authenticated original MOD_arrays parameter')
 a=p.parse_args();assert not a.output.exists()
 bindings=json.loads(a.old_bindings.read_text());probe=json.loads((a.old_probe/'PROBE16.json').read_text())
 assert probe['status']=='ACTUAL_ROOT_PROCESS_HISTORY_AND_INTEGRAL_CONSUMERS_PASS'
 assert probe['accepted_manifest_sha256']==H(a.old_bindings.read_bytes())
 assert bindings['files'][str(a.seed.resolve())]==H(a.seed.read_bytes())==probe['seed']['sha256']
 oldbuild=a.old_bundle/'BUILD.json'
 assert bindings['files'][str(oldbuild.resolve())]==H(oldbuild.read_bytes())==probe['BUILD_sha256']
 old=json.loads(oldbuild.read_text());new=json.loads((a.new_bundle/'BUILD.json').read_text())
 assert old['identity']['private_process_state10']['policy']=='compact-module-state-v1'
 assert new['identity']['private_process_state10']['policy']=='compact-module-state-v2'
 assert old['inputs']==new['inputs'],'input identities differ; representation projection refused'
 assert old['identity']['compiler_sha256']==new['identity']['compiler_sha256']
 assert old['identity']['donor_flags']==new['identity']['donor_flags']
 assert old['identity']['target'].startswith('x86_64-'), 'Selected native int4/logical4/real8 little-endian ABI only'
 for name,digest in new['identity']['donor_generated'].items():
  assert H((a.new_bundle/name).read_bytes())==digest,('New compiled-source postimage changed',name)
 inventory=a.old_bundle/'PRIVATE_PROCESS_INVENTORY10.json'
 assert H(inventory.read_bytes())==old['identity']['private_process_state10']['inventory_sha256']
 fields=next(x['fields']for x in json.loads(inventory.read_text())['owners']if x['module']=='MOD_re_global')
 matches=re.findall(r'SHARED_SLICE16_AUTHENTIC_PRIVATE_AND_ROOT_OFFSET\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)',(a.old_probe/'native.stdout').read_text())
 assert len(matches)==1;length,offset,size,n=map(int,matches[0])
 with zipfile.ZipFile(a.seed)as z:
  infos=z.infolist();assert len({i.filename for i in infos})==len(infos),'Duplicate original native ZIP members'
  members={i.filename:(i,z.read(i))for i in infos}
 native=members['macro.bin'][1];assert native.count(b'S5PVT014')==1
 start=native.index(b'S5PVT014');private=native[start:]
 assert len(private)==length and private.endswith(b'S5PVEND1')
 observed=(a.old_probe/'run/actual-private16.bin').read_bytes()
 assert observed==private and H(private)==probe['seed']['private_sha256'],'old full-private equality not authenticated'
 assert private[8:72].decode()==old['identity']['private_process_state10']['schema']
 root=private[offset:offset+size];projected,checks=transform_root(root,fields,n,a.macp)
 schema=new['identity']['private_process_state10']['schema'].encode();assert len(schema)==64
 successor=b'S5PVT016'+schema+private[72:offset]+projected+private[offset+size:]
 result=native[:start]+successor
 assert result[:start]==native[:start]
 assert successor[72:offset]==private[72:offset]
 assert successor[offset+len(projected):]==private[offset+size:]
 with zipfile.ZipFile(a.output,'w')as z:
  for name,(info,data)in members.items():z.writestr(info,result if name=='macro.bin'else data)
 with zipfile.ZipFile(a.output)as z:
  for name,(info,data)in members.items():assert z.read(name)==(result if name=='macro.bin'else data)
 proof=dict(role='MANUFACTURED_TEST_ONLY_LOSSLESS_ROOT_REPRESENTATION_SEED_NOT_PUBLIC_RESTART',old_authority=bindings['authority'],old_bindings_sha256=H(a.old_bindings.read_bytes()),old_seed_sha256=H(a.seed.read_bytes()),old_probe_sha256=H((a.old_probe/'PROBE16.json').read_bytes()),old_full_private_sha256=H(private),old_BUILD_sha256=H(oldbuild.read_bytes()),new_BUILD_sha256=H((a.new_bundle/'BUILD.json').read_bytes()),old_root_offset=offset,old_root_bytes=size,new_root_bytes=len(projected),numnod=n,macp=a.macp,fields=checks,unchanged_public_prefix_sha256=H(native[:start]),unchanged_plant_record_sha256=H(private[72:offset]),unchanged_other_owners_and_thermal_sha256=H(private[offset+size:]),new_private_sha256=H(successor),output_sha256=H(a.output.read_bytes()),all_other_zip_members_literal=True,checkpoint_json_literal=True,BUILD_or_input_identity_rewritten=False,public_restart_admission=False,warm_prefix_replayed=False,controller_sha256=H(Path(__file__).read_bytes()))
 a.output.with_suffix('.TRANSFORM16.json').write_text(json.dumps(proof,indent=2)+'\n')
 print(proof['role'])
if __name__=='__main__':main()
