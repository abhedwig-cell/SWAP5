"""Fresh independent old72 complete-byte read under actual73 source."""
import argparse,json,struct
from pathlib import Path
from tests.nomacro_science71.git_bytes import H,git,blobs,RetainedArchive
from tests.nomacro_science73.source_scope import check,BASE
from tests.nomacro_science73.prepare_material_input import PIN
def main(o0,o2,output):
 actor=check()['actual_head'];old=RetainedArchive(PIN);rows=[];frames=[]
 for opt,folder in [('O0',o0),('O2',o2)]:
  b=json.loads((folder/'BUILD.json').read_bytes());assert b['status']=='CURRENT73_OLD72_ORIGINAL34_ROBIN_FULL_BYTES_PRESERVED'
  assert b['actual_compiles']==b['actual_links']==b['actual_model_processes']==1 and len(b['reused_objects'])==43
  for ref in [b['actual_source'],actor]:assert {p:H(v) for p,v in blobs(ref,b['model_source_sha256']).items()}==b['model_source_sha256']
  cache=RetainedArchive(b['retained_compiler_custody'])
  for path,row in b['reused_objects'].items():
   body=cache.read(row['member']);assert H(body)==row['sha256']==H((folder/(str(list(b['model_source_sha256']).index(path))+'.o')).read_bytes())
  assert H((folder/'preserve_robin73.exe').read_bytes())==b['executable_sha256']
  for event in b['events']:
   assert event['returncode']==0
   for stream in ['stdout','stderr']:
    body=(folder/(event['kind']+'.'+stream)).read_bytes();assert H(body)==event[stream+'_sha256']
    if stream=='stderr':assert not body
  prefix='science72-original-profile513-'+opt+('-v2' if opt=='O0' else '-v1')+'/compiled/'
  prior=json.loads(old.read(prefix+'BUILD.json'))
  original_event=next(e for e in prior['events'] if e['kind']=='model_original_cold')
  current_event=next(e for e in b['events'] if e['kind']=='model_original_cold')
  assert current_event['command'][4:7]==original_event['command'][4:7]
  stdout=(folder/'model_original_cold.stdout').read_bytes();assert stdout==old.read(prefix+'model_original_cold.stdout')
  before=old.read(prefix+'original/checkpoint.bin');accepted=old.read(prefix+'original/hot/accepted.bin')
  assert (folder/'cold/before.bin').read_bytes()==before
  assert (folder/'cold/accepted.bin').read_bytes()==(folder/'cold/terminal-cold.bin').read_bytes()==accepted
  assert len(before)==len(accepted)==3632
  words=struct.unpack('<454Q',accepted);assert words[:3]==(0x53354A5745303731,1,34)
  assert (folder/'checkpoint.bin').read_bytes()==before and (folder/'expected-accepted.bin').read_bytes()==accepted
  rows.append(dict(optimization=opt,actual_producer=b['actual_source'],all_original_measured_stdout_literal=True,
   full_native_before_accepted_and_cold_literal=True,before_sha256=H(before),accepted_sha256=H(accepted),stdout_sha256=H(stdout),
   original_context_labels_are_comparison_inputs_not_current_source_attestation=True))
  frames.append((before,accepted))
 assert frames[0]==frames[1]
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 result=dict(status='CURRENT73_OLD72_ORIGINAL34_ROBIN_FULL_BYTES_INDEPENDENTLY_READ',actual_reader=actor,
  rows=rows,retained_original_custody=PIN,O0_O2_full_native_byte_equality=True,
  old_closed_owners_executed=False,old_owner_HEAD_projected=False,
  reader_compiler_executions=0,reader_model_executions=0,
  whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--o0',type=Path,required=True);p.add_argument('--o2',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
 a=p.parse_args();main(a.o0,a.o2,a.output)
