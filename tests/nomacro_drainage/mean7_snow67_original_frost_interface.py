"""Read original mean7/Frost constitutive argument coupling; zero model days.

The original warm application SOURCE/BUILD remains its original identity.
A separate instrumented main makes function-parameter probes after original
initialization, restores SWFROST, and exits without a physical timestep.
This is not an active-Frost application, restart or admission qualification.
"""
from pathlib import Path
import argparse,hashlib,json,math,os,shutil,struct,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from explicit_bottom9_runtime import m
H=lambda b:hashlib.sha256(b).hexdigest()
PARENT='eb778d199e00657812c506381ec7f8a569863f6f'
FIELDS=('head1','head2','dz1','dz2','theta1','theta2','warm_K1','warm_K2','floor_K1','floor_K2','half_K1','half_K2','mean7_warm','mean7_floor','mean7_half','mean1_warm','mean1_floor','mean1_half','actual_original_K_floor')
BLOCK="""   block
      use iso_fortran_env,only:int64
      use MOD_grid,only:dz
      use MOD_MvG,only:watcon,hconduc,hconode_vsmall,fl_use_tables
      use MOD_swap_base,only:swfrost
      real(8),external::hcomean
      real(8)::w67(2),k67(2,3),v67(19)
      integer::old_frost67,j67,u67
      if(numnod/=34)error stop 'Unexpected original67 parameter grid'
      if(fl_use_tables)error stop 'Original67 constitutive parameter probe requires the actual analytic node-law branch'
      old_frost67=swfrost
      if(old_frost67/=0)error stop 'Original67 control must retain its warm input identity'
      swfrost=1
      do j67=1,2
         w67(j67)=watcon(j67,h(j67))
         k67(j67,1)=hconduc(j67,h(j67),w67(j67),1d0)
         k67(j67,2)=hconduc(j67,h(j67),w67(j67),0d0)
         k67(j67,3)=hconduc(j67,h(j67),w67(j67),0.5d0)
      end do
      v67(1:12)=[h(1),h(2),dz(1),dz(2),w67(1),w67(2),k67(1,1),k67(2,1), &
                   k67(1,2),k67(2,2),k67(1,3),k67(2,3)]
      v67(13)=hcomean(7,k67(1,1),k67(2,1),dz(1),dz(2),2,h(1),h(2))
      v67(14)=hcomean(7,k67(1,2),k67(2,2),dz(1),dz(2),2,h(1),h(2))
      v67(15)=hcomean(7,k67(1,3),k67(2,3),dz(1),dz(2),2,h(1),h(2))
      v67(16)=hcomean(1,k67(1,1),k67(2,1),dz(1),dz(2),2,h(1),h(2))
      v67(17)=hcomean(1,k67(1,2),k67(2,2),dz(1),dz(2),2,h(1),h(2))
      v67(18)=hcomean(1,k67(1,3),k67(2,3),dz(1),dz(2),2,h(1),h(2))
      v67(19)=hconode_vsmall
      open(newunit=u67,file='mean7-frost-interface67.bin',access='stream',form='unformatted',status='new',action='write')
      write(u67)'S5M7FR67',numnod,old_frost67,swfrost,2,v67
      swfrost=old_frost67
      write(u67)swfrost
      close(u67)
   end block
"""

def main():
 p=argparse.ArgumentParser()
 for k in ('provider','build','profile','native-witness','inputs','work','output'):p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--reuse-compiled-observation',type=Path);a=p.parse_args()
 g=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=g('rev-parse','HEAD').decode().strip();assert not g('status','--porcelain=v1','--untracked-files=all','--ignored')
 assert not g('diff','--name-only',PARENT,'HEAD','--','app','src','tools','reference')
 assert a.work.is_dir() and (a.reuse_compiled_observation is not None or not list(a.work.iterdir())) and not a.output.exists();a.output.mkdir()
 prior_raw=(a.profile/'RESULT.json').read_bytes();prior=json.loads(prior_raw);build_raw=(a.build/'BUILD.json').read_bytes();build=json.loads(build_raw)
 old_raw=(a.native_witness/'RESULT.json').read_bytes();old=json.loads(old_raw)
 assert prior['actual_source']=='0665a71946f0a61c350699899e22b96ba103f3db' and prior['optimization']==a.optimization
 assert H(build_raw)==prior['actual_BUILD_sha256']==old['actual_BUILD_sha256']
 inputs={x.relative_to(a.inputs).as_posix():x.read_bytes() for x in a.inputs.rglob('*') if x.is_file()}
 assert {k:H(v) for k,v in inputs.items()}==prior['input_inventory']==build['inputs']
 actual_selectors=m.e.switches(inputs['swap.swp'].decode('cp1252'));assert all(actual_selectors.get(k)==0 for k in ('SWFROST','SWSNOW','SWTILL'))
 selection=json.loads((R/'integration/f-ci/nomacro-complete01/SWKMEAN67_SNOW_FROST_SOURCE_AND_INTERFACE_TEST_SELECTION_V1.json').read_bytes());pin=selection['A']['actual_contexts'][a.optimization]
 assert H(build_raw)==pin['original_member_pins']['original_BUILD']['sha256'] and H(prior_raw)==pin['original_member_pins']['original_profile']['sha256'] and H(old_raw)==pin['original_member_pins']['original_native_observer']['sha256']
 assert old['actual_model_producer']==prior['actual_source'] and old['original_profile_sha256']==H(prior_raw)
 for name,member in pin['actual_original_local_module_files'].items():assert H((a.build/name).read_bytes())==member['sha256']
 prep_raw=(a.provider/'PREPARED.json').read_bytes();assert H(prep_raw)=='a2f529bc5d69c9e15bdda4c7aeb643a48685b50e10c2c1fce9eb639faf8a2da5'
 identity=build['identity'];compiler=shutil.which('gfortran');assert compiler and H(Path(compiler).read_bytes())==identity['compiler_sha256']
 assert '-'+a.optimization in identity['donor_flags']
 q=dict(status='RUNNING_ORIGINAL67_MEAN7_FROST_FUNCTION_PARAMETER_PROBE_NOT_ACTIVE_FROST_MODEL',actual_observer_source=head,actual_executed_controller_sha256=H(Path(__file__).read_bytes()),actual_original_model_producer=prior['actual_source'],actual_original_BUILD_sha256=H(build_raw),actual_original_profile_sha256=H(prior_raw),actual_original_native_observer_sha256=H(old_raw),optimization=a.optimization,actual_original_qualified_archive_adoption=pin,parameter_context_is_original_zero_day_initialization_not_active_Frost_or_checkpoint_restore=True,actual_analytic_constitutive_branch_asserted_before_probe=True,original_input_inventory=prior['input_inventory'],original_input_SWFROST_unchanged=0,probe_only_temporarily_sets_global_SWFROST_1_and_restores=True,original_uninstrumented_SOURCE_or_BUILD_rebound=False,active_frost_application_or_restart_qualified=False,reference_correction_or_reduction_formula_invented=False,physical_model_days=0,commands=[])
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8')
 save()
 def run(cmd,role,**kw):
  tick=time.perf_counter();v=subprocess.run(list(map(str,cmd)),capture_output=True,timeout=60,**kw);q['commands'].append(dict(role=role,command=list(map(str,cmd)),returncode=v.returncode,seconds=time.perf_counter()-tick,stdout_sha256=H(v.stdout),stderr_sha256=H(v.stderr)));(a.output/(role+'.stdout')).write_bytes(v.stdout);(a.output/(role+'.stderr')).write_bytes(v.stderr);save()
  if role=='original-zero-day-initialization-and-parameter-probe':assert v.returncode==100 and b'HYBRID_READY' in v.stdout and b'HYBRID_DAY_RETURN' not in v.stdout and b'Swap normal completion!' in v.stdout
  else:v.check_returncode()
  return v
 try:
  objects=[];q['actual_linked_original_objects']={}
  for name,pin in old['actual_linked_objects'].items():
   path=Path(pin['path']);assert path.name==name and H(path.read_bytes())==pin['sha256'];objects.append(path);q['actual_linked_original_objects'][name]=dict(pin)
  assert all(n in q['actual_linked_original_objects'] for n in ('functions.o','MOD_MvG_functions.o','MOD_Kavg_Szym.o'))
  library=a.provider/'build/ttutil-obj/libttutil.a';assert H(library.read_bytes())==identity['ttutil_library']==old['ttutil_library_sha256']
  original=(a.build/'swap_main.f90').read_bytes();assert H(original)==identity['donor_generated']['swap_main.f90'];text=original.decode('cp1252').replace('\r\n','\n');ready=[x for x in text.splitlines(keepends=True) if "'HYBRID_READY'" in x];assert len(ready)==1
  changed=text.replace(ready[0],BLOCK+ready[0],1);assert changed.replace(BLOCK+ready[0],ready[0],1)==text
  source=a.work/'readonly-original67-interface-main.f90';source.write_bytes(changed.encode('cp1252'))
  (a.output/'original-swap_main.f90').write_bytes(original);(a.output/source.name).write_bytes(source.read_bytes())
  q['actual_main_source_inverse']=dict(original_raw_sha256=H(original),original_LF_sha256=H(text.encode('cp1252')),probe_sha256=H(source.read_bytes()),whole_original_main_recovered_by_removing_only_explicit_parameter_probe=True)
  obj=a.work/'readonly-main.o';exe=a.work/('original67-interface.exe' if os.name=='nt' else 'original67-interface')
  flags=identity['donor_flags']
  if a.reuse_compiled_observation is None:
   run([compiler,*flags,'-I',a.build,'-I',a.provider/'build/swap-obj','-I',a.provider/'build/ttutil-obj','-c',source,'-o',obj],'compile-separate-probe-main',cwd=a.work)
   run([compiler,'-o',exe,*objects,obj,library],'link-separate-original-object-probe',cwd=a.work)
   q['actual_probe_compilation_source']=head
  else:
   original_failure_raw=(a.reuse_compiled_observation/'RESULT.json').read_bytes();failure=json.loads(original_failure_raw)
   assert failure['status']=='FAILED_ORIGINAL67_FUNCTION_PARAMETER_OBSERVER_NOT_A_MODEL_RESULT' and failure['error']=="TypeError('scandir: path should be string, bytes, os.PathLike or None, not dict')"
   assert [(x['role'],x['returncode']) for x in failure['commands']]==[('compile-separate-probe-main',0),('link-separate-original-object-probe',0)]
   assert failure['actual_original_BUILD_sha256']==H(build_raw) and failure['actual_main_source_inverse']==q['actual_main_source_inverse'] and failure['actual_linked_original_objects']==q['actual_linked_original_objects']
   assert H(obj.read_bytes())==failure['probe_object_sha256'] and H(exe.read_bytes())==failure['probe_executable_sha256']
   for command in failure['commands']:
    for tail in ('stdout','stderr'):assert H((a.reuse_compiled_observation/(command['role']+'.'+tail)).read_bytes())==command[tail+'_sha256']
   q.update(actual_probe_compilation_source=failure['actual_probe_compilation_source'] if 'actual_probe_compilation_source' in failure else failure['actual_observer_source'],original_failed_observer_status_preserved=failure['status'],original_failed_observer_sha256=H(original_failure_raw),original_failed_observer_path=str(a.reuse_compiled_observation/'RESULT.json'),original_compiler_commands_reused=2,original_failure_had_no_native_initialization=True)
  q['probe_object_sha256']=H(obj.read_bytes());q['probe_executable_sha256']=H(exe.read_bytes())
  for x in (obj,exe):(a.output/x.name).write_bytes(x.read_bytes())
  project=m.e.load(a.inputs,original_output=True);worker=a.work/'original-worker';m.h.prepare_column(a.inputs,worker,m.h.ColumnStart('original',0,None,None),True,True,project)
  run([exe,'./swap.swp'],'original-zero-day-initialization-and-parameter-probe',cwd=worker,input=b'0 0\n')
  witness=(worker/'mean7-frost-interface67.bin').read_bytes();(a.output/'mean7-frost-interface67.bin').write_bytes(witness)
  assert len(witness)==28+8*len(FIELDS) and witness[:8]==b'S5M7FR67' and struct.unpack_from('<4i',witness,8)==(34,0,1,2) and struct.unpack_from('<i',witness,len(witness)-4)[0]==0
  values=dict(zip(FIELDS,struct.unpack_from('<'+str(len(FIELDS))+'d',witness,24)));assert all(math.isfinite(x) for x in values.values())
  floor=values['actual_original_K_floor'];assert floor>=0
  for node in (1,2):
   warm,low,half=(values[k+str(node)] for k in ('warm_K','floor_K','half_K'));assert warm>low>=0 and struct.pack('<d',low)==struct.pack('<d',floor);assert abs(half-(warm+low)*.5)<=128*2**-52*max(1.,abs(warm))
  assert len({struct.pack('<d',values[k]) for k in ('mean7_warm','mean7_floor','mean7_half')})==1 and values['mean7_warm']>floor
  assert values['mean1_warm']>values['mean1_half']>values['mean1_floor'] and values['mean1_floor']==floor
  for name,pin in q['actual_linked_original_objects'].items():assert H(Path(pin['path']).read_bytes())==pin['sha256']
  assert (a.build/'BUILD.json').read_bytes()==build_raw and (a.build/'swap_main.f90').read_bytes()==original and g('rev-parse','HEAD').decode().strip()==head and not g('status','--porcelain=v1','--untracked-files=all','--ignored')
  q.update(status='ACTUAL_ORIGINAL67_FROST_NODAL_FLOOR_RESPONSE_AND_MEAN7_ARGUMENT_INDEPENDENCE_OBSERVED_NOT_ACTIVE_FROST_QUALIFIED',actual_native_witness_sha256=H(witness),actual_values=values,actual_native_initializations=1,Fortran_compiler_commands_in_complete_probe_lineage=2,compiler_commands_executed_this_observation=sum(x['role'] in ('compile-separate-probe-main','link-separate-original-object-probe') for x in q['commands']),mean7_coefficients_bitexact_across_actual_nodal_reductions=True,original_floor_retained=True,no_physical_flux_or_active_frost_domain_claim=True,reference_interface_contract_remains_open=True)
 except Exception as error:q.update(status='FAILED_ORIGINAL67_FUNCTION_PARAMETER_OBSERVER_NOT_A_MODEL_RESULT',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,flush=True)
if __name__=='__main__':main()
