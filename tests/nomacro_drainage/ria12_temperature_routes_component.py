"""Actual original reader/temperature dispatch versus current production profile."""
from pathlib import Path
import argparse,hashlib,json,shutil,subprocess,sys,time
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'app/hybrid_water'))
import user_prepare
from daily_host import NO_MACRO_FP_FLAGS
SHA=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for name in ['reference-work','input','build-root','output']:p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--optimization',choices=['O0','O2'],required=True);a=p.parse_args()
 git=lambda *v:subprocess.check_output(['git','-c','gc.auto=0','-c','maintenance.auto=false',*v],cwd=R)
 head=git('rev-parse','HEAD');assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 assert a.build_root.is_dir() and not any(a.build_root.iterdir());a.output.mkdir()
 user_prepare.validate(a.reference_work)
 objects=a.reference_work/'build/swap-obj';tt=a.reference_work/'build/ttutil-obj'
 input_before=a.input.read_bytes();assert SHA(input_before)=='4f1bbd1eea49481fce9ce88b2dff92f18c9daf8cbc49071ec8df0b9a19809355'
 # Five-node controlled grid exactly retained from FVQ58; not a new field input.
 grid_source=R/'tests/fci/test_fci43_restricted_soil_temperature_independent.f90'
 template=Path(__file__).with_name('ria12_temperature_routes_probe.f90')
 q=dict(status='RUNNING_ACTUAL_COMMITTED_ORIGINAL_AND_CURRENT_TEMPERATURE_COMPONENT',actual_source=head.decode().strip(),optimization=a.optimization,actual_controller_sha256=SHA(Path(__file__).read_bytes()),actual_driver_sha256=SHA(template.read_bytes()),controlled_grid_source=dict(file=grid_source.relative_to(R).as_posix(),sha256=SHA(grid_source.read_bytes())),actual_original_input=dict(path=str(a.input),sha256=SHA(input_before)),actual_PREPARED_sha256=SHA((a.reference_work/'PREPARED.json').read_bytes()),actual_toolchain=user_prepare.toolchain(),compiler=[],native=[],source_files={},model_days=0,model_executions=0,historical_project_claim=False,runtime_admission=False,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_bytes((json.dumps(q,indent=2)+'\n').encode())
 def run(command,label,native=False):
  start=time.perf_counter();v=subprocess.run(list(map(str,command)),cwd=a.build_root,capture_output=True,timeout=60)
  for ext,data in [('stdout',v.stdout),('stderr',v.stderr)]:(a.output/(label+'.'+ext)).write_bytes(data)
  q['native' if native else 'compiler'].append(dict(command=list(map(str,command)),returncode=v.returncode,seconds=time.perf_counter()-start,stdout_sha256=SHA(v.stdout),stderr_sha256=SHA(v.stderr)));save();v.check_returncode();return v
 def symbols(paths,flag):
  raw=subprocess.check_output(['nm','-g',flag,'--format=posix',*map(str,paths)],cwd=a.build_root,timeout=60).decode();result={};current=None
  for line in raw.splitlines():
   if line.endswith(':'):current=Path(line[:-1]);result[current]=set()
   elif current is not None and line.strip():result[current].add(line.split()[0])
  assert set(result)==set(paths);return result
 save()
 try:
  sources=['src/transaction/mod_transaction_reference.f90','src/solver/mod_soil_water_solver_contract.f90','src/solver/mod_process_hydraulic_view.f90','src/process/mod_soil_temperature_contract.f90','src/process/mod_restricted_soil_temperature.f90','tests/nomacro_drainage/ria12_temperature_routes_probe.f90']
  flags=['gfortran','-'+a.optimization,'-ffree-line-length-none','-fcheck=all','-fimplicit-none','-finit-local-zero','-ffpe-trap=invalid,zero,overflow',*NO_MACRO_FP_FLAGS,'-I'+str(a.build_root),'-I'+str(objects),'-I'+str(tt),'-J'+str(a.build_root)]
  scalar_flags=['-fno-tree-loop-vectorize','-fno-tree-slp-vectorize']
  flags.extend(scalar_flags)
  q['component_transcendental_policy']='same-platform-scalar-original-and-current-strict-bit-identity-v2'
  q['component_only_scalar_flags']=scalar_flags
  original_temperature=a.reference_work/'build/swap-selected/temperature.f90'
  oracle_object=a.build_root/'same_policy_original_temperature.o'
  run([*flags,'-c',original_temperature,'-o',oracle_object],'compile-exact-original-temperature-same-policy')
  q['same_policy_original_temperature_oracle']=dict(source_sha256=SHA(original_temperature.read_bytes()),object_sha256=SHA(oracle_object.read_bytes()),original_source_modified=False,original_SDK_object_modified=False)
  current=[]
  for i,name in enumerate(sources):
   source=R/name;raw=source.read_bytes();q['source_files'][name]=dict(bytes=len(raw),sha256=SHA(raw));(a.output/source.name).write_bytes(raw)
   target=a.build_root/('current-'+str(i)+'.o');run([*flags,'-c',source,'-o',target],'compile-'+str(i));current.append(target)
  files=sorted(v for v in objects.glob('*.o') if v.name!='swap_main.o');defined=symbols(files,'--defined-only');undefined=symbols(files,'--undefined-only');lookup={}
  for f,values in defined.items():
   for value in values:lookup.setdefault(value,f)
  selected={lookup[s] for values in symbols(current,'--undefined-only').values() for s in values if s in lookup}
  while True:
   before=set(selected)
   for f in before:selected.update(lookup[s] for s in undefined[f] if s in lookup)
   if before==selected:break
  original_temperature_objects=[f for f in selected if f.name=='temperature.o'];assert len(original_temperature_objects)==1
  q['original_mixed_SDK_temperature_object']=dict(name='temperature.o',sha256=SHA(original_temperature_objects[0].read_bytes()))
  q['original_object_closure']=[dict(name=f.name,bytes=f.stat().st_size,sha256=SHA(f.read_bytes())) for f in sorted(selected) if f.name!='temperature.o']
  q['same_policy_original_temperature_oracle']['original_mixed_SDK_temperature_replaced_only_in_component_link']=True
  q['symbol_inspections']=[]
  for path,label in [(original_temperature_objects[0],'original-mixed-SDK-temperature-undefined-symbols'),(current[4],'current-scalar-temperature-undefined-symbols'),(oracle_object,'same-policy-original-temperature-undefined-symbols')]:
   inspected=subprocess.run(['nm','-u',str(path)],capture_output=True,timeout=30);inspected.check_returncode()
   for extension,data in [('stdout',inspected.stdout),('stderr',inspected.stderr)]:(a.output/(label+'.'+extension)).write_bytes(data)
   if path in [current[4],oracle_object]:assert b'_ZGV' not in inspected.stdout,'Scalar component unexpectedly calls vector transcendentals'
   q['symbol_inspections'].append(dict(label=label,returncode=inspected.returncode,stdout_sha256=SHA(inspected.stdout),stderr_sha256=SHA(inspected.stderr)));save()

  q['actual_TTUtil_library_sha256']=SHA((tt/'libttutil.a').read_bytes())
  for folder in ['swap-src/SWAP','swap-selected']:
   source=a.reference_work/'build'/folder/'temperature.f90';raw=source.read_bytes();name=folder.replace('/','-')+'-temperature.f90';(a.output/name).write_bytes(raw);q['source_files'][str(source)]=dict(bytes=len(raw),sha256=SHA(raw))
  executable=a.build_root/('temperature_routes'+('.exe' if sys.platform=='win32' else ''))
  mixed=a.build_root/('mixed_sdk_temperature_diagnostic'+('.exe' if sys.platform=='win32' else ''))
  run([*flags,*current,*sorted(selected),tt/'libttutil.a','-o',mixed],'link-original-mixed-SDK-diagnostic')
  local_input=a.build_root/'actual.swp';local_input.write_bytes(input_before)
  diagnostic=run([mixed,'actual.swp','DIAGNOSTIC'],'actual-mixed-SDK-diagnostic-not-qualification',True)
  assert not diagnostic.stderr and diagnostic.stdout.count(b'ORIGINAL_MIXED_PROFILE_DIAGNOSTIC ')==30
  assert b'ORIGINAL_MIXED_PROFILE_DIAGNOSTIC_COMPLETE_NOT_A_QUALIFICATION_PASS' in diagnostic.stdout
  q['mixed_original_SDK_diagnostic']=dict(status='DIAGNOSTIC_ONLY_NEVER_A_QUALIFICATION_PASS',different_words=diagnostic.stdout.count(b'ORIGINAL_MIXED_COMPONENT_WORD_DIFFERENCE '),executable_sha256=SHA(mixed.read_bytes()),original_failed_bit_identity_probe_preserved=True)
  (a.output/mixed.name).write_bytes(mixed.read_bytes())
  linked=[oracle_object if f.name=='temperature.o' else f for f in sorted(selected)]
  run([*flags,*current,*linked,tt/'libttutil.a','-o',executable],'link-actual-same-policy-production-providers')

  # Original SWAP stores SWPFILNAM in its original short character field.
  # Preserve the input bytes and use a local relative name within that field.
  local_input=a.build_root/'actual.swp';local_input.write_bytes(input_before)
  assert local_input.read_bytes()==input_before
  q['actual_executable_sha256']=SHA(executable.read_bytes())
  q['actual_original_reader_argument']='actual.swp'
  q['original_input_bytes_unchanged']=True
  save()
  child=run([executable,'actual.swp'],'actual-original-and-current-profiles',True)
  assert not child.stderr and child.stdout.count(b'ACTUAL_ANALYTICAL_PROFILE_EXACT ')==30
  assert b'ORIGINAL_CURRENT_ANALYTICAL_COMPONENT_30_EXACT_ROWS_TWO_INVALID_DAYS_REFUSED' in child.stdout
  (a.output/executable.name).write_bytes(executable.read_bytes());(a.output/'actual-original-input.swp').write_bytes(input_before)
  q.update(status='ACTUAL_ORIGINAL_CURRENT_ANALYTICAL_TEMPERATURE_COMPONENT_30_BIT_EXACT_ROWS_PASS_NOT_RUNTIME_ADMITTED',original_reader_initialization_exact=True,current_original_profile_bit_exact_rows=30,current_invalid_day_contract_refusals=2,actual_executable_sha256=SHA(executable.read_bytes()),original_temperature_module_modified=False,coefficient_or_field_input_invented=False)
 except Exception as error:q.update(status='FAILED_ACTUAL_TEMPERATURE_COMPONENT_NOT_QUALIFIED',error=repr(error));raise
 finally:save()
 assert a.input.read_bytes()==input_before and git('rev-parse','HEAD')==head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 print(q['status'],a.optimization,len(selected),flush=True)


if __name__=='__main__':main()
