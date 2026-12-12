"""Independent read of actual checkpoint programs and complete native payloads."""
import argparse,gzip,json,struct,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import H,git,RetainedArchive
from tests.nomacro_science91.build_gate91 import BASE,GATE,PIN
def read(folder,output=None):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');b=json.loads((folder/'GATE_BUILD91.json').read_bytes());producer=b['actual_source'];ar=RetainedArchive(PIN)
 assert b['baseline_source']==BASE and b['retained_declaration_source']==PIN and b['all_context_units_fresh_current_compiler'] and not b['historical_compiler_objects_reused']
 old=git('show',BASE+':'+GATE);new=git('show',producer+':'+GATE);assert old.count(b'numnod<1.or.')==1 and new==old.replace(b'numnod<1.or.',b'numnod<2.or.',1)
 expected={'arrays_selected.f90':ar.read('local-O0/arrays_selected.f90'),'variables.f90':ar.read('local-O0/variables.f90'),'declarations.f90':ar.read('local-O0/declarations.f90'),'driver91.f90':git('show',producer+':tests/nomacro_science91/checkpoint_gate91.f90'),'baseline_gate91.f90':old,'current_gate91.f90':new}
 assert set(b['source_units'])==set(expected)
 for name,body in expected.items():assert (folder/name).read_bytes()==body and b['source_units'][name]==dict(bytes=len(body),sha256=H(body))
 assert [b[k] for k in ['actual_compiles','actual_links','actual_gate_programs','original_thermal_steps','original_water_crop_steps','original_project_periods','excluded_pair_actual_selections']]==[6,2,8,0,0,0,0]
 baseline_mod=(folder/'BASELINE_PUBLIC_INTERFACE.mod.gz').read_bytes();current_mod=(folder/'hybrid_output_thermal_domain.mod').read_bytes();a,c=map(gzip.decompress,[baseline_mod,current_mod]);assert a.splitlines()[0].endswith(b'created from baseline_gate91.f90') and c.splitlines()[0].endswith(b'created from current_gate91.f90') and a.count(b'baseline_gate91.f90')==1 and a.replace(b'baseline_gate91.f90',b'current_gate91.f90',1)==c
 assert b['public_mod_sha256']==dict(baseline=H(baseline_mod),current=H(current_mod)) and b['public_mod_raw_bytes_exact']==(baseline_mod==current_mod) and b['fresh_public_mod_interface_exact_after_only_actual_source_filename']
 endian=None;payloads={}
 for name,row in b['gate_payloads'].items():
  raw=(folder/name).read_bytes();assert row==dict(bytes=len(raw),sha256=H(raw));payloads[name]=raw
  if name=='current-N1.bin':assert not raw;continue
  assert name in ['baseline-N1.bin','baseline-N2.bin','current-N2.bin'] and len(raw)==88
  n=1 if name=='baseline-N1.bin' else 2;expected=[80,*([1,n,0,0,0,1,0,0,1,2]*2),80];matches=[e for e in ['<','>'] if list(struct.unpack(e+'22i',raw))==expected];assert len(matches)==1
  if endian is None:endian=matches[0]
  else:assert endian==matches[0]
 assert set(payloads)=={'baseline-N1.bin','baseline-N2.bin','current-N1.bin','current-N2.bin'} and payloads['current-N2.bin']==payloads['baseline-N2.bin']
 labels=set();counts={'baseline_success':0,'current_refusal':0,'current_success':0}
 for row in b['rows']:
  phase,n,mode=row['phase'],row['N'],row['operation'];label=f'{phase}-N{n}-{mode}';assert label==row['label'] and label not in labels and phase in ['baseline','current'] and n in [1,2] and mode in ['write','read'];labels.add(label)
  out=(folder/(label+'.stdout')).read_bytes();err=(folder/(label+'.stderr')).read_bytes();assert H(out)==row['stdout_sha256'] and H(err)==row['stderr_sha256']
  refused=phase=='current' and n==1;assert row['refused']==refused
  if refused:assert row['returncode']!=0 and b'Invalid original thermal output domain' in err and b'ACTUAL91_THERMAL_DOMAIN_GATE_RETURNED' not in out;counts['current_refusal']+=1
  else:assert row['returncode']==0 and not err and b'ACTUAL91_THERMAL_DOMAIN_GATE_RETURNED' in out;counts['baseline_success' if phase=='baseline' else 'current_success']+=1
  assert row['actual_path']==(f'{phase}-N{n}.bin' if mode=='write' else f'baseline-N{n}.bin')
 assert len(labels)==8 and counts==dict(baseline_success=4,current_refusal=2,current_success=2)
 r=dict(status='INDEPENDENT91_EARLY_UNSUPPORTED_N1_REFUSAL_AND_EXACT_SUPPORTED_N2_CHECKPOINT_PASS',actual_model_producer=producer,actual_independent_reader=actor,optimization=b['optimization'],counts=counts,actual_compiles=6,actual_links=2,actual_neutral_gate_programs=8,original_thermal_steps=0,original_water_crop_steps=0,original_project_periods=0,native_payload_endian=endian,N2_payload_sha256=H(payloads['current-N2.bin']),N2_full_payload_exact_baseline=True,raw_module_bytes_equal=baseline_mod==current_mod,complete_public_module_interface_equal_after_only_actual_source_filename=True,original_local_compiler_module_filename_refusal_preserved=True,B1_patch_selected=False,production_B1_heat_defect_established=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0,root_task_active=True)
 assert actor==git('rev-parse','HEAD').decode().strip() and not git('status','--porcelain')
 if output is not None:output.write_text(json.dumps(r,indent=2)+'\n')
 return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(json.dumps(read(a.input,a.output)))
