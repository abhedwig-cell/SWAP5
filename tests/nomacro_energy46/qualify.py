"""Bound executions, own-state cold/refusal checks and independent energy audit."""
import argparse,hashlib,json,pathlib,shutil,subprocess,sys,time
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy46 import reference,source
H=lambda b:hashlib.sha256(b).hexdigest()

def binding(build,inputs):
 bm=json.loads((build/'BUILD.json').read_bytes());em=json.loads((inputs/'EMITTED46.json').read_bytes());exe=build/('thermal46.exe' if sys.platform=='win32' else 'thermal46')
 assert H(exe.read_bytes())==bm['executable_sha256'] and H((inputs/'INPUT.dat').read_bytes())==em['input_sha256'] and H((inputs/'CASES.json').read_bytes())==em['cases_sha256']
 assert source.git('cat-file','blob',bm['actual_source']+':tests/nomacro_energy46/driver.f90')==source.git('cat-file','blob','HEAD:tests/nomacro_energy46/driver.f90')
 b=dict(input_binding=em['input_binding'],input_sha256=em['input_sha256'],build_sha256=H((build/'BUILD.json').read_bytes()),exe_sha256=H(exe.read_bytes()),actual_build_source=bm['actual_source'],compiler_sha256=bm['compiler_sha256'])
 return b,H(json.dumps(b,sort_keys=True,separators=(',',':')).encode()),exe

def execute(build,inputs,output):
 scope=source.check();b,identity,exe=binding(build,inputs);output.mkdir(exist_ok=False);record=dict(binding=b,model_binding=identity,actual_execution_source=scope['actual_source'],runs=[])
 for mode,state in [('full',None),('cold',output/'full/STATE-000052.bin'),('refusal',output/'full/STATE-000028.bin')]:
  out=output/mode;out.mkdir();shutil.copyfile(inputs/'INPUT.dat',out/'INPUT.dat');args=[str(exe),mode,identity]+([] if state is None else [str(state)]);start=time.monotonic();p=subprocess.run(args,cwd=out,capture_output=True,timeout=120)
  (out/'STDOUT.txt').write_bytes(p.stdout);(out/'STDERR.txt').write_bytes(p.stderr);record['runs'].append(dict(mode=mode,argv=args,returncode=p.returncode,seconds=time.monotonic()-start,stdout_sha256=H(p.stdout),stderr_sha256=H(p.stderr)));(output/'EXECUTION.json').write_text(json.dumps(record,indent=2)+'\n');assert p.returncode==0,(mode,p.stderr.decode(errors='replace'))
 return record

def audit(build,inputs,output,execution):
 scope=source.check();b,identity,exe=binding(build,inputs);assert execution['binding']==b and execution['model_binding']==identity and len(execution['runs'])==3
 cases=json.loads((inputs/'CASES.json').read_bytes());reports={};files={}
 for record,(mode,first,count) in zip(execution['runs'],[('full',1,81),('cold',53,29),('refusal',29,2)]):
  d=output/mode;assert record['mode']==mode and record['returncode']==0 and H((d/'STDOUT.txt').read_bytes())==record['stdout_sha256'] and H((d/'STDERR.txt').read_bytes())==record['stderr_sha256'];assert (d/'INPUT.dat').read_bytes()==(inputs/'INPUT.dat').read_bytes()
  assert record['argv'][:3]==[str(exe),mode,identity]
  if mode!='full':assert pathlib.Path(record['argv'][3]).read_bytes()==(output/'full'/('STATE-000052.bin' if mode=='cold' else 'STATE-000028.bin')).read_bytes()
  fresh=reference.inspect(d,cases,first);assert fresh['frames']==count and fresh['refusal_seen']==(mode=='refusal');reports[mode]=fresh;(d/'INDEPENDENT.json').write_text(json.dumps(fresh,indent=2)+'\n')
  states=sorted(d.glob('STATE-*.bin'));assert len(states)==(82 if mode=='full' else count)
  for f in states:
   if mode!='full':assert f.read_bytes()==(output/'full'/f.name).read_bytes()
  for f in d.iterdir():
   if f.is_file():files[mode+'/'+f.name]=dict(sha256=H(f.read_bytes()),bytes=f.stat().st_size)
 assert (output/'full/FINAL_STATE.bin').read_bytes()==(output/'cold/FINAL_STATE.bin').read_bytes()
 assert (output/'refusal/FINAL_STATE.bin').read_bytes()==(output/'full/STATE-000030.bin').read_bytes()
 assert (output/'refusal/REFUSAL_BEFORE.bin').read_bytes()==(output/'refusal/REFUSAL_AFTER.bin').read_bytes()
 # An incompatible model identity must be refused before any thermal frame.
 wrong=output/'wrong-binding'
 if not wrong.exists():
  wrong.mkdir();shutil.copyfile(inputs/'INPUT.dat',wrong/'INPUT.dat');bad=('0' if identity[0]!='0' else '1')+identity[1:];p=subprocess.run([str(exe),'cold',bad,str(output/'full/STATE-000052.bin')],cwd=wrong,capture_output=True,timeout=30);(wrong/'STDOUT.txt').write_bytes(p.stdout);(wrong/'STDERR.txt').write_bytes(p.stderr);(wrong/'RETURN.json').write_text(json.dumps(dict(returncode=p.returncode,wrong_model_binding=bad))+'\n')
 bad_record=json.loads((wrong/'RETURN.json').read_bytes());assert bad_record['returncode']!=0 and bad_record['wrong_model_binding']!=identity and b'CHECKPOINT_MODEL_OR_CONTEXT_REFUSAL' in (wrong/'STDERR.txt').read_bytes() and b'FRAME46' not in (wrong/'STDOUT.txt').read_bytes() and not list(wrong.glob('STATE-*.bin'))
 bm=json.loads((build/'BUILD.json').read_bytes());result=dict(status='BOUNDED_OFFLINE_FROZEN_WATER34_TRUE_FULL_ENERGY_THERMAL_COLD_INTERNAL_REFUSAL_PASS',actual_reader_source=scope['actual_source'],actual_reader_sha256=H((ROOT/'tests/nomacro_energy46/reference.py').read_bytes()),actual_execution_source=execution.get('actual_execution_source',b['actual_build_source']),actual_build_source=b['actual_build_source'],compiler_sha256=b['compiler_sha256'],optimization=bm['optimization'],binding=b,model_binding=identity,independent=reports,files=files,cold_all_29_owned_states_exact=True,refusal_owned_state_all_bytes_exact=True,valid_retry_without_owned_restore_exact=True,wrong_model_binding_refused_before_frame=True,retained_numeric_objects=6,new_compile_link_invocations=bm['compiler_executions'],whole_new_public_runtime_qualified=False,whole_application_empty_warm_ice_transition_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',old_original_periods_executed=0,excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k not in ['files','independent','binding']});return result

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--build',type=pathlib.Path,required=True);p.add_argument('--inputs',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--existing-execution',type=pathlib.Path);a=p.parse_args();execution=json.loads(a.existing_execution.read_bytes()) if a.existing_execution else execute(a.build.resolve(),a.inputs.resolve(),a.output.resolve());audit(a.build.resolve(),a.inputs.resolve(),a.output.resolve(),execution)
