"""Fresh exact retained71 component-byte comparison under actual73 source."""
import argparse,json
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science73.source_scope import check
ROOT=Path(__file__).resolve().parents[2]
def main(o0,o2,output):
 actor=check()['actual_head'];old=RetainedArchive(json.loads((ROOT/'integration/nomacro-science71/LOCAL_JOINT_CUSTODY.json').read_bytes()))
 rows=[];cross=[]
 for opt,folder in [('O0',o0),('O2',o2)]:
  b=json.loads((folder/'BUILD.json').read_bytes());assert b['status']=='CURRENT73_OLD71_ABSENCE_COMPONENT_FULL_BYTES_PRESERVED'
  assert b['actual_compiles']==b['actual_links']==1 and b['actual_cases']==12 and b['actual_model_processes']==2
  assert len(b['reused_objects'])==43 and not b['old_closed_owners_executed'] and not b['old_owner_HEAD_projected']
  for ref in [b['actual_source'],actor]:assert {p:H(v) for p,v in blobs(ref,b['model_source_sha256']).items()}==b['model_source_sha256']
  cache=RetainedArchive(b['retained_compiler_custody'])
  for path,row in b['reused_objects'].items():
   assert H(cache.read(row['member']))==row['sha256']==H((folder/(str(list(b['model_source_sha256']).index(path))+'.o')).read_bytes())
  assert H((folder/'preserve_joint73.exe').read_bytes())==b['executable_sha256']
  for event in b['events']:
   assert event['returncode']==0
   for channel in ['stdout','stderr']:
    raw=(folder/(event['kind']+'.'+channel)).read_bytes();assert H(raw)==event[channel+'_sha256']
    if channel=='stderr':assert not raw
  prefix='science71-joint-surface-'+opt+('-v3' if opt=='O0' else '-v1')+'/compiled/'
  assert (folder/'ACTUAL_WATER_INPUT.txt').read_bytes()==old.read(prefix+'ACTUAL_WATER_INPUT.txt')
  for n in [2,4]:
   raw=(folder/f'model_N{n}.stdout').read_bytes();assert raw==old.read(prefix+f'model_N{n}.stdout')
   native=[line for line in raw.decode().splitlines() if line.startswith(('BEFORE ','ACCEPTED '))]
   assert len(native)==12 and all(len(line.split())==81+11*n for line in native)
   rows.append(dict(opt=opt,nodes=n,all_original_component_bytes_equal=True,full_native_frames=len(native),sha256=H(raw)))
   if opt=='O2':
    other=[line for line in (o0/f'model_N{n}.stdout').read_text().splitlines() if line.startswith(('BEFORE ','ACCEPTED '))]
    assert native==other;cross.extend(native)
 assert len(cross)==24 and actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 r=dict(status='CURRENT73_OLD71_ABSENCE_FULL_COMPONENT_BYTES_INDEPENDENTLY_READ',actual_reader=actor,rows=rows,retained_component_custody=old.pin,original_full_native_frame_comparisons=48,O0_O2_full_native_frame_pairs=24,actual_previously_completed_cases=24,actual_previously_completed_late_heat_refusals=24,actual_previously_completed_forged_frame_refusals=120,reader_compiler_executions=0,reader_model_executions=0,old_closed_owners_executed=False,old_owner_HEAD_projected=False,whole_SWAP_energy_qualified=False,original_Windows71_SIGSEGV_still_unresolved=True,excluded_pair_actual_selections=0)
 output.write_text(json.dumps(r,indent=2)+'\n');print(r['status'])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--o0',type=Path,required=True);p.add_argument('--o2',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.o0,a.o2,a.output)
