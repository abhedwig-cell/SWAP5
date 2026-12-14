"""Read actual owned bytes, original native custody and fixed-origin energy.

No model execution, trace filtering, residual port or tolerance change.
"""
import argparse,io,json,struct,zipfile
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H
from tests.nomacro_science112.custody import Archive
from tests.nomacro_science112.inspect import LogicalPath
from app.soil_energy08.protocol import frames
from tests.nomacro_energy26.reference import local_reader,native_state
from tests.nomacro_science111.ledger import audit as prefix_audit
R=Path(__file__).resolve().parents[2]
B1_SOURCE='92c39d296f41a60cfe3b66f8d1886ea938a53b4e0ea49e7ae1a23dd9680bd338'

def opaque(body):
 assert len(body)>104
 h=struct.unpack_from('<13Q',body);assert h[0]==0x4231505249563135 and h[1]>=1 and h[3]==34 and h[10:12]==(8,8)
 assert h[6:10]==tuple(int(B1_SOURCE[i:i+16],16) for i in range(0,64,16))
 signed=lambda v:v if v<2**63 else v-2**64
 assert len(body)==104+8*(8*h[2]+2+max(signed(h[4]),0)+max(signed(h[5]),0))
 value=0x105B105B105B105B
 for byte in body[104:]:value=(((value<<1)|(value>>63))&((1<<64)-1))^byte
 assert value==h[12]
 return dict(bytes=len(body),sha256=H(body),generation=h[1],nodes=h[3],source_member_sha256=B1_SOURCE,opaque_checksum_valid=True)

def inspect(work,raw,negative,output,original_read=None,material_binding=None,resolve_checkpoint=Path):
 assert not git('status','--porcelain') and (output is None or not output.exists());actor=git('rev-parse','HEAD').decode().strip()
 cache=work/'science121-retained-energy112-cache-v1';material=material_binding if material_binding is not None else json.loads((cache/'MATERIALIZATION116.json').read_bytes());archive=None if original_read else Archive(material['retained']);read_original=original_read or archive.read;local,_,_=local_reader();contexts={}
 for opt in ['O0','O2']:
  base=raw/('retry-'+opt);q=json.loads((base/'INTERNAL_APPLICATION121.json').read_bytes());assert q['status']=='ACTUAL_SAME_WORKER_B1_INTERNAL_ROLLBACK_DIRECT_RETRY_AND_FULL_NATIVE_EQUAL_RETAINED_ORIGINAL'
  assert q['worker_pid_unchanged'] and not q['original_legacy_worker_replaced'] and q['real_worker_children']==1 and q['accepted_suffix_days']==1
  assert q['original_binding']['build']['actual_energy_donor_sha256']!=q['control_binding']['build']['actual_energy_donor_sha256'];assert q['original_binding']==q['control_binding']['build']['internal_rollback_qualification121']['original_binding']
  directory=base/'application/original';witness=(directory/'INTERNAL_RETRY121.txt').read_text().splitlines();fields=witness[0].split();assert len(fields)==12 and fields[:2]==['REFUSAL121','2006'] and fields[6:10]==['T']*4 and witness[1].split()[:2]==['DIRECT_RETRY121','0']
  assert float(fields[4])!=0 and float(fields[5])==2*float(fields[4]);images={}
  for kind in ['B1','THERMAL','WATER','CANOPY']:
   a=(directory/(kind+'_BEFORE.bin')).read_bytes();b=(directory/(kind+'_REFUSED.bin')).read_bytes();assert a==b
   images[kind]=opaque(a) if kind=='B1' else dict(bytes=len(a),sha256=H(a))
   assert q['actual_owned_images'][kind]['before_sha256']==q['actual_owned_images'][kind]['after_sha256']==H(a)
  assert images['THERMAL']['bytes']==(3*34+2)*8+12
  checkpoint=resolve_checkpoint(q['accepted_checkpoint']);teacher=read_original(q['teacher']['logical']);assert len(teacher)==q['teacher']['bytes'] and H(teacher)==q['teacher']['sha256']
  members={}
  with zipfile.ZipFile(checkpoint) as a,zipfile.ZipFile(io.BytesIO(teacher)) as b:
   for name in ['result.end','macro.bin']:
    value=a.read(name);assert value==b.read(name);members[name]=dict(bytes=len(value),sha256=H(value))
  initial=cache/opt/'accepted-day1.zip';energy=prefix_audit(directory,initial,checkpoint);leaf=local(directory,initial_temperature=native_state(initial)[1]);assert energy['prefix111']['fixed_prefix_and_local_gate_J_cm2']=='1e-9'
  original=list(frames(LogicalPath(read_original,'local/'+opt+'/public/application/selected/full/original/energy08-trace.txt')));actual=list(frames(directory/'energy08-trace.txt'));assert actual and actual==[v for v in original if actual[0][0]<=v[0]<=actual[-1][0]] and energy['prefix111']['thermal_prefixes']==len(actual)
  nbase=negative/('omitted-'+opt);n=json.loads((nbase/'INTERNAL_APPLICATION121.json').read_bytes());nd=nbase/'application/original';lines=(nd/'INTERNAL_RETRY121.txt').read_text().splitlines();f=lines[0].split();assert f[:2]==['REFUSAL121','2006'] and f[6:10]==['F','T','T','T'] and lines[1:] == ['OMITTED_PRIVATE_RESTORE121_DETECTED']
  assert not (nbase/'application/accepted-column-1-day-2.zip').exists() and n['accepted_suffix_days']==0 and n['real_worker_children']==1
  failed_close=n['status']=='INTERNAL_ROLLBACK_APPLICATION_QUALIFICATION_FAILED'
  if failed_close:assert opt=='O0' and 'Cannot close a failed or already closed host' in n['exception'] and n['actual_owned_images']
  else:assert n['status']=='ACTUAL_OMITTED_PRIVATE_RESTORE_DISCRIMINATED_BEFORE_DIRECT_RETRY_NO_ACCEPTED_NATIVE'
  before=(nd/'B1_BEFORE.bin').read_bytes();after=(nd/'B1_REFUSED.bin').read_bytes();opaque(before);opaque(after);assert len(before)==len(after) and before[104:]!=after[104:]
  for kind in ['THERMAL','WATER','CANOPY']:assert (nd/(kind+'_BEFORE.bin')).read_bytes()==(nd/(kind+'_REFUSED.bin')).read_bytes()
  contexts[opt]=dict(actual_same_worker_refusal_status=2006,direct_retry_status=0,actual_owned_rollback_images=images,full_native_equal_original=members,actual_original_thermal_frames_unchanged=len(actual),energy=energy,local=leaf,negative=dict(actual_B1_payload_changed=True,no_accepted_checkpoint=True,post_control_harness_close_failure_preserved=failed_close,before=opaque(before),after=opaque(after)))
 result=dict(status='INDEPENDENT_ACTUAL_SAME_WORKER_B1_ROLLBACK_RETRY_FULL_NATIVE_AND_COMPLETE_DECLARED_PREFIX_ENERGY_PASS',actual_reader_source=actor,contexts=contexts,thermal_prefixes=sum(v['actual_original_thermal_frames_unchanged'] for v in contexts.values()),actual_internal_thermal_refusals=2,actual_omitted_private_restore_controls=2,accepted_changed_suffix_days=2,original_full_periods_reexecuted=0,compiler_executions=0,model_executions=0,all_legacy_private_heap_qualified=False,whole_SWAP_energy_qualified=False,joint121_original_application_owner_selected=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0,root_task_active=True)
 if output is not None:output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='contexts'}))
 return result

if __name__=='__main__':
 p=argparse.ArgumentParser()
 for name in ['work','raw','negative','output']:p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();inspect(a.work,a.raw,a.negative,a.output)
