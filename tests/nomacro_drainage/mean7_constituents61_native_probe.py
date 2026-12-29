"""Read actual initialized table through the genuine model object; zero model days."""
from pathlib import Path
import argparse,hashlib,json,re,shutil,struct,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m
from mean7_constituents61 import describe
from mean7_constituents61_native import domain
H=lambda b:hashlib.sha256(b).hexdigest()


def recover(a):
 """Complete a readonly check from original normal Exit(100) observation."""
 prior_path=a.existing_observation/'RESULT.json';raw=prior_path.read_bytes();old=json.loads(raw)
 assert old['status']=='FAILED_READONLY_MEAN7_NATIVE_WITNESS_NOT_MODEL_OR_ADMISSION' and len(old['commands'])==3
 assert [v['returncode'] for v in old['commands']]==[0,0,100]
 for v in old['commands']:
  for tail in ['stdout','stderr']:assert H((a.existing_observation/(v['role']+'.'+tail)).read_bytes())==v[tail+'_sha256']
 out=(a.existing_observation/'actual-original-initialization.stdout').read_bytes();assert b'HYBRID_READY' in out and b'HYBRID_DAY_RETURN' not in out and b'Swap normal completion!' in out
 build=(a.build/'BUILD.json').read_bytes();assert H(build)==old['actual_BUILD_sha256'];main=(a.build/'swap_main.f90').read_bytes();text=main.decode('cp1252').replace('\r\n','\n')
 assert re.search(r'(?mi)^\s*Call Exit\(100\)',text) and H(main)==old['diagnostic_source_inverse']['original_raw_sha256']
 assert (a.existing_observation/'original-swap_main.f90').read_bytes()==main
 source=a.work/'readonly-mean7-probe-main.f90';assert H(source.read_bytes())==old['diagnostic_source_inverse']['probe_sha256']
 assert H((a.work/'readonly-main.o').read_bytes())==old['probe_object_sha256']
 exe=a.work/('readonly-mean7-probe.exe' if sys.platform=='win32' else 'readonly-mean7-probe');assert H(exe.read_bytes())==old['probe_executable_sha256']
 for v in old['actual_linked_objects'].values():assert H(Path(v['path']).read_bytes())==v['sha256']
 project=m.e.load(a.inputs,original_output=True);t=describe(a.inputs)['table'];witness=(a.existing_observation/'original/mean7-input-witness.bin').read_bytes();header=list(struct.unpack_from('<6i',witness,0));assert header==domain(project)
 words=t.numh+(t.nodes+1)*t.numh*t.numh;expected=struct.pack('<'+str(t.numh)+'d',*t.heads)+b''.join(struct.pack('<d',t.value(b,i,j)) for j in range(t.numh) for i in range(t.numh) for b in range(t.nodes+1))
 assert len(witness)==24+8*words and witness[24:]==expected
 q=dict(old);q.update(status='ACTUAL_PRODUCTION_MEAN7_OBJECT_ALL_LOADED_PARAMETER_BITS_AND_READONLY_MAIN_INVERSE_PASS_ZERO_MODEL_DAYS',actual_original_probe_observer=old['actual_observer'],actual_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),original_observer_failure_retained=True,original_failed_report_sha256=H(raw),original_failed_report_path=str(prior_path),actual_legacy_normal_exit_code=100,actual_original_Call_Exit100_source_verified=True,reused_original_observation=str(a.existing_observation),native_header=header,actual_native_witness_sha256=H(witness),actual_native_parameter_words=words,all_actual_head_and_matrix_binary64_bits_match_independent_file_decoder=True,all_uninstrumented_model_source_BUILD_and_linked_object_bytes_unchanged=True,Fortran_compiler_commands_in_original_observation=2,native_initializations_in_original_observation=1,Fortran_compiler_commands_executed_this_read=0,native_initializations_executed_this_read=0)
 a.output.mkdir();(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(q['status'],'READ_ORIGINAL_NORMAL_EXIT100_WITHOUT_REEXECUTION',flush=True)


def main():
 p=argparse.ArgumentParser()
 for key in ['inputs','reference-work','build','profile','work','output']:p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--existing-observation',type=Path)
 a=p.parse_args()
 if a.existing_observation is not None:return recover(a)
 assert a.work.is_dir() and not list(a.work.iterdir());a.output.mkdir()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 project=m.e.load(a.inputs,original_output=True);meta,inputs=m.validate_bundle(a.build,a.reference_work,project);original_build=(a.build/'BUILD.json').read_bytes();prior=json.loads((a.profile/'RESULT.json').read_bytes());assert prior['status']=='BOUNDED_MEAN7_CONSTITUENT61_FOURDAY_WATER_CONSTITUENT_EXACT_FULL_NATIVE_COLD_AND_OUTPUT_PASS_NOT_ADMITTED' and prior['actual_BUILD_sha256']==H(original_build)
 q=dict(status='RUNNING_READONLY_ACTUAL_MEAN7_NATIVE_INPUT_WITNESS',actual_observer=head,actual_model_producer=prior['actual_source'],actual_BUILD_sha256=H(original_build),actual_original_profile_result_sha256=H((a.profile/'RESULT.json').read_bytes()),commands=[],physical_model_periods=0,instrumented_probe_not_relabelled_as_uninstrumented_model=True,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save()
 def run(cmd,role,**kwargs):
  start=time.perf_counter();v=subprocess.run(list(map(str,cmd)),capture_output=True,timeout=60,**kwargs);item=dict(role=role,command=list(map(str,cmd)),returncode=v.returncode,seconds=time.perf_counter()-start,stdout_sha256=H(v.stdout),stderr_sha256=H(v.stderr));q['commands'].append(item);(a.output/(role+'.stdout')).write_bytes(v.stdout);(a.output/(role+'.stderr')).write_bytes(v.stderr);save()
  if role=='actual-original-initialization':assert v.returncode==100 and b'HYBRID_READY' in v.stdout and b'Swap normal completion!' in v.stdout
  else:v.check_returncode()
  return v
 try:
  identity=meta['identity'];compiler=shutil.which('gfortran');assert compiler and H(Path(compiler).read_bytes())==identity['compiler_sha256']
  raw=(a.build/'swap_main.f90').read_bytes();assert H(raw)==identity['donor_generated']['swap_main.f90'];text=raw.decode('cp1252').replace('\r\n','\n')
  use='use MOD_grid, only: numnod';addition='use MOD_Kavg_Szym,only:mean7_input_witness\n';assert text.count(use)==1
  lines=[line for line in text.splitlines(keepends=True) if "'HYBRID_READY'" in line];assert len(lines)==1;ready=lines[0]
  block="   block\n      integer::mean7_probe_unit\n      open(newunit=mean7_probe_unit,file='mean7-input-witness.bin',access='stream',form='unformatted',status='new',action='write')\n      call mean7_input_witness(mean7_probe_unit)\n      close(mean7_probe_unit)\n   end block\n"
  changed=text.replace(use,addition+use,1).replace(ready,block+ready,1);assert changed.replace(addition+use,use,1).replace(block+ready,ready,1)==text
  (a.output/'original-swap_main.f90').write_bytes(raw);source=a.work/'readonly-mean7-probe-main.f90';source.write_bytes(changed.encode('cp1252'));(a.output/source.name).write_bytes(source.read_bytes())
  q['diagnostic_source_inverse']=dict(original_raw_sha256=H(raw),original_LF_sha256=H(text.encode('cp1252')),probe_sha256=H(source.read_bytes()),whole_original_main_recovered_by_removing_only_readonly_witness=True)
  provider=a.reference_work/'build/swap-obj';ttutil=a.reference_work/'build/ttutil-obj';objects=[];q['actual_linked_objects']={}
  for name,pin in identity['donor_objects'].items():
   path=provider/name;assert H(path.read_bytes())==pin;objects.append(path);q['actual_linked_objects'][name]=dict(path=str(path),sha256=pin,role='UNCHANGED_ACTUAL_PROVIDER_OBJECT')
  for path in sorted(a.build.glob('*.o')):
   if path.name=='swap_main.o':continue
   assert path.name not in q['actual_linked_objects'];objects.append(path);q['actual_linked_objects'][path.name]=dict(path=str(path),sha256=H(path.read_bytes()),role='UNCHANGED_ACTUAL_MODEL_BUILD_OBJECT')
  assert 'MOD_Kavg_Szym.o' in q['actual_linked_objects'] and q['actual_linked_objects']['MOD_Kavg_Szym.o']['role']=='UNCHANGED_ACTUAL_MODEL_BUILD_OBJECT'
  library=ttutil/'libttutil.a';assert H(library.read_bytes())==identity['ttutil_library']
  flags=identity['donor_flags'];obj=a.work/'readonly-main.o';exe=a.work/('readonly-mean7-probe.exe' if sys.platform=='win32' else 'readonly-mean7-probe')
  run([compiler,*flags,'-I',a.build,'-I',provider,'-I',ttutil,'-c',source,'-o',obj],'compile-readonly-main',cwd=a.work)
  run([compiler,'-o',exe,*objects,obj,library],'link-readonly-probe',cwd=a.work);q['probe_object_sha256']=H(obj.read_bytes());q['probe_executable_sha256']=H(exe.read_bytes())
  worker=a.output/'original';m.h.prepare_column(inputs,worker,m.h.ColumnStart('original',0,None,None),True,True,project)
  v=run([exe,'./swap.swp'],'actual-original-initialization',cwd=worker,input=b'0 0\n');assert b'HYBRID_READY' in v.stdout and b'HYBRID_DAY_RETURN' not in v.stdout
  witness=(worker/'mean7-input-witness.bin').read_bytes();header=list(struct.unpack_from('<6i',witness,0));assert header==domain(project)
  t=describe(a.inputs)['table'];words=t.numh+(t.nodes+1)*t.numh*t.numh;assert len(witness)==24+8*words
  expected=struct.pack('<'+str(t.numh)+'d',*t.heads)+b''.join(struct.pack('<d',t.value(b,i,j)) for j in range(t.numh) for i in range(t.numh) for b in range(t.nodes+1))
  assert witness[24:]==expected
  for path,role in [(provider/name,'UNCHANGED_ACTUAL_PROVIDER_OBJECT') for name in identity['donor_objects']]+[(p,'UNCHANGED_ACTUAL_MODEL_BUILD_OBJECT') for p in a.build.glob('*.o') if p.name!='swap_main.o']:
   assert H(path.read_bytes())==q['actual_linked_objects'][path.name]['sha256']
  assert (a.build/'BUILD.json').read_bytes()==original_build and (a.build/'swap_main.f90').read_bytes()==raw
  q.update(status='ACTUAL_PRODUCTION_MEAN7_OBJECT_ALL_LOADED_PARAMETER_BITS_AND_READONLY_MAIN_INVERSE_PASS_ZERO_MODEL_DAYS',native_header=header,actual_native_witness_sha256=H(witness),actual_native_parameter_words=words,all_actual_head_and_matrix_binary64_bits_match_independent_file_decoder=True,all_uninstrumented_model_source_BUILD_and_linked_object_bytes_unchanged=True,Fortran_compiler_commands=2,native_initializations=1)
 except Exception as error:q.update(status='FAILED_READONLY_MEAN7_NATIVE_WITNESS_NOT_MODEL_OR_ADMISSION',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],flush=True)


if __name__=='__main__':main()
