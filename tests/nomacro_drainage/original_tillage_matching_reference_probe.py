"""Actual original/reference matching-read diagnostics and distinct native state.

The diagnostic wrapper only injects signalling-NaN sentinels into private tables
and reports the real original Change_Tillage_Info IEEE outcome. It is stripped
exactly to the production generator output. No physical input or model days.
"""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,os,shutil,struct,subprocess,sys,time
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
import original_tillage_matching_reference as reference
import original_tillage_workspace_checkpoint as workspace
import original_tillage_workspace_state_probe as previous
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
SHA=lambda raw:hashlib.sha256(raw).hexdigest()


def diagnostic_wrapper(raw):
 decl=b'   public :: hybrid_tillage_matching_probe\r\n'
 lines=['   subroutine hybrid_tillage_matching_probe(raised, poisoned)',
 '      use, intrinsic :: iso_fortran_env, only: int64',
 '      use, intrinsic :: ieee_exceptions, only: ieee_invalid, ieee_get_halting_mode, ieee_set_halting_mode, ieee_set_flag, ieee_get_flag',
 '      use, intrinsic :: ieee_arithmetic, only: ieee_is_nan',
 '      logical, intent(out) :: raised, poisoned','      logical :: old_halting',
 '      real(8) :: sentinel',
 '      ! Adversarial technical memory sentinel, not a physical parameter.',
 '      if (.not.allocated(TAB_Rho_match).or..not.allocated(TAB_N_match)) error stop "table workspace"',
 '      call ieee_get_halting_mode(ieee_invalid,old_halting)',
 '      call ieee_set_halting_mode(ieee_invalid,.false.)',
 "      sentinel=transfer(int(z'7ff0000000000001',int64),0d0)",
 '      TAB_Rho_match=sentinel; TAB_N_match=sentinel',
 '      call ieee_set_flag(ieee_invalid,.false.)',
 '      call Change_Tillage_Info(1)',
 '      call ieee_get_flag(ieee_invalid,raised)',
 '      poisoned=ieee_is_nan(Slope_match(1))',
 '      call ieee_set_flag(ieee_invalid,.false.)',
 '      call ieee_set_halting_mode(ieee_invalid,old_halting)',
 '   end subroutine hybrid_tillage_matching_probe','']
 body=('\r\n'.join(lines)+'\r\n').encode('cp1252')
 declaration=b'   public :: DoTillage\r\n';contains=b'   contains\r\n'
 assert raw.count(declaration)==raw.count(contains)==1
 result=raw.replace(declaration,declaration+decl,1).replace(contains,contains+body,1)
 assert result.replace(declaration+decl,declaration,1).replace(contains+body,contains,1)==raw
 return result


def driver(is_reference):
 text=previous.driver()
 needle='logical::ok\n';assert text.count(needle)==1
 text=text.replace(needle,'logical,parameter::reference_variant='+('.true.' if is_reference else '.false.')+'\nlogical::raised,poisoned\n'+needle)
 needle='call equal_initial(a,b)\n';assert text.count(needle)>1
 lines=["if(trim(mode)/='cold_reject')then",'call hybrid_tillage_matching_probe(raised,poisoned)',
 'if(model<3)then','if(reference_variant)then',
 'if(raised.or.poisoned)error stop "Reference read inactive matching tables"',
 "write(*,'(a)')'REFERENCE_INACTIVE_MATCHING_READ_AND_DERIVED_SLOPE_AVOIDED'",'else',
 'if(.not.raised.or..not.poisoned)error stop "Original invalid-read witness missing"',
 "write(*,'(a)')'ORIGINAL_INACTIVE_MATCHING_READ_IEEE_INVALID_AND_POISONED_SLOPE_WITNESS'",'end if','else',
 'if(.not.raised.or..not.poisoned)error stop "Model3 invalid sentinel role changed"',
 "write(*,'(a)')'MODEL3_INVALID_SENTINEL_ROLE_PRESERVED_NOT_PHYSICAL_QUALIFICATION'",'end if',
 'call hybrid_tillage_restore_initial(a,ok)','if(.not.ok)error stop "Diagnostic cleanup restore"',
 'call hybrid_tillage_capture_initial(b,ok)','if(.not.ok)error stop "Diagnostic cleanup capture"',
 'call equal_initial(a,b)','end if']
 return text.replace(needle,needle+'\n'.join(lines)+'\n',1)


def expected_native(phase,model,variant):
 raw=previous.expected_native(phase,model)
 if variant=='reference':raw=(b'SW5TMI01' if phase=='initial' else b'SW5TMP01')+reference.REFERENCE_SHA.encode()+raw[72:]
 return raw


def main():
 p=argparse.ArgumentParser();p.add_argument('--build-root',type=Path);p.add_argument('--build-O0',type=Path);p.add_argument('--build-O2',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--reference-work',type=Path,required=True)
 p.add_argument('--optimization',nargs='+',choices=['O0','O2'],default=['O0','O2']);p.add_argument('--compiler',type=Path)
 a=p.parse_args();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 assert len(a.optimization)==len(set(a.optimization))
 assert a.build_root is None or len(a.optimization)==1
 roots={opt:(a.build_root if a.build_root is not None else getattr(a,'build_'+opt)) for opt in a.optimization}
 assert all(root is not None and root.is_dir() and not list(root.iterdir()) for root in roots.values());a.output.mkdir()
 provider=a.reference_work;prepared=json.loads((provider/'PREPARED.json').read_bytes())
 for name,digest in prepared['provider_files'].items():assert SHA((provider/name).read_bytes())==digest
 compiler=a.compiler or (Path('C:/msys64/ucrt64/bin/gfortran.exe') if os.name=='nt' else Path(shutil.which('gfortran')))
 assert SHA(compiler.read_bytes())==prepared['toolchain']['gfortran']['sha256']
 original=(provider/'build/swap-selected/tillage.f90').read_bytes();physical_reference=reference.reference(original)
 assert physical_reference==(R/'reference/swap-4.3.1/patches/NOMACRO-TILLAGE-MATCHING-READS-01/reference-tillage.f90').read_bytes()
 q=dict(status='RUNNING_ORIGINAL_REFERENCE_COMPONENT_NOT_PHYSICAL_QUALIFICATION',actual_source=head,actual_controller_sha256=SHA(Path(__file__).read_bytes()),actual_reference_generator_sha256=SHA(Path(reference.__file__).read_bytes()),original_source_sha256=SHA(original),explicit_reference_source_sha256=SHA(physical_reference),actual_compiler_sha256=SHA(compiler.read_bytes()),original_provider_record_sha256=SHA((provider/'PREPARED.json').read_bytes()),compiler_executions=0,link_executions=0,model_executions=0,model_days=0,scientific_input_parameters_invented=False,diagnostic_sentinels_are_adversarial_not_physical_inputs=True,contexts=[])
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8')
 save();compiled={};native_images={}
 with ExitStack() as stack:
  old=Archive(GitArchiveSource(R,'b9200802b93ff8d9bbbdf5d078c28052a11e6dff'),'ORIGINAL_TILLAGE_WORKSPACE34_WINDOWS_RAW_V1',stack)
  for opt in a.optimization:
   for variant in ['original','reference']:
    build=roots[opt]/(opt+'-'+variant);build.mkdir();production=workspace.source(original) if variant=='original' else reference.source(original);instrumented=diagnostic_wrapper(production)
    (build/'production-tillage.f90').write_bytes(production);(build/'tillage.f90').write_bytes(instrumented);(build/'technical_driver.f90').write_text(driver(variant=='reference'),encoding='utf8',newline='\n')
    flags=['-'+opt,'-fcheck=all','-ffree-line-length-none','-ffp-contract=off','-fno-fast-math','-fsignaling-nans','-frounding-math','-march=x86-64','-mtune=generic','-I.','-I'+str(provider/'build/swap-obj'),'-I'+str(provider/'build/ttutil-obj')]
    commands=[]
    def run(command,kind):
     started=time.perf_counter();child=subprocess.run(list(map(str,command)),cwd=build,capture_output=True,timeout=45)
     prefix='command-'+str(len(commands));(build/(prefix+'.stdout')).write_bytes(child.stdout);(build/(prefix+'.stderr')).write_bytes(child.stderr)
     commands.append(dict(command=list(map(str,command)),kind=kind,cwd=str(build),returncode=child.returncode,seconds=time.perf_counter()-started,stdout=prefix+'.stdout',stderr=prefix+'.stderr'))
     q[kind+'_executions']=q.get(kind+'_executions',0)+1;save();child.check_returncode();return child
    run([compiler,*flags,'-c','tillage.f90'],'compiler');run([compiler,*flags,'-c','technical_driver.f90'],'compiler')
    objects=[build/'tillage.o' if f.name=='tillage.o' else f for f in sorted((provider/'build/swap-obj').glob('*.o')) if f.name!='swap_main.o']
    exe=build/('technical-state.exe' if os.name=='nt' else 'technical-state');run([compiler,'-fcheck=all','-o',exe,build/'technical_driver.o',*objects,provider/'build/ttutil-obj/libttutil.a'],'link')
    compiled[(opt,variant)]=dict(exe=exe,build=build)
    for phase in ['initial','post']:
     for model in [1,2,3]:
      path=build/(phase+'-'+str(model)+'.bin');args=[exe,phase,str(model)]
      for mode in ['warm','cold']:
       child=run([*args,mode,path],'technical_'+mode);assert b'ORIGINAL_TILLAGE_COMPLETE_WORKSPACE_DEFINED_STATE_NATIVE_PASS' in child.stdout
       if phase=='initial':
        marker=(b'MODEL3_INVALID_SENTINEL_ROLE_PRESERVED' if model==3 else (b'REFERENCE_INACTIVE_MATCHING_READ_AND_DERIVED_SLOPE_AVOIDED' if variant=='reference' else b'ORIGINAL_INACTIVE_MATCHING_READ_IEEE_INVALID_AND_POISONED_SLOPE_WITNESS'))
        assert marker in child.stdout
      raw=path.read_bytes();assert raw==expected_native(phase,model,variant)==Path(str(path)+'.cold.bin').read_bytes()
      if variant=='original':assert raw==old.get('builds/'+opt+'/'+phase+'-'+str(model)+'.bin')
      native_images[(opt,variant,phase,model)]=raw
      controls={'magic':b'X'+raw[1:],'source':raw[:8]+b'0'+raw[9:],'binding':raw[:72]+b'b'+raw[73:],'schema':raw[:136]+struct.pack('<i',2)+raw[140:],'allocation_bound':raw[:140]+struct.pack('<i',2147483647)+raw[144:],'nonfinite':raw[:168]+struct.pack('<d',float('nan'))+raw[176:],'truncated':raw[:-1],'trailer':raw+b'X'}
      for name,poison in controls.items():
       target=build/(phase+'-'+str(model)+'-'+name+'.bin');target.write_bytes(poison);child=run([*args,'cold_reject',target],'technical_negative');assert b'WORKSPACE_NATIVE_CORRUPTION_REFUSED_NO_MUTATION' in child.stdout
      q['contexts'].append(dict(optimization=opt,variant=variant,phase=phase,model=model,actual_source=head,native_bytes=len(raw),native_sha256=SHA(raw),fresh_cold_exact=True,all_eight_native_corruption_roles={k:SHA(v) for k,v in controls.items()},original_native_bytes_preserved=variant=='original',reference_native_identity_distinct=variant=='reference',initial_matching_read_witness=(None if phase!='initial' else ('MODEL3_INVALID_SENTINEL_PRESERVED' if model==3 else ('ORIGINAL_IEEE_INVALID_WITNESS' if variant=='original' else 'REFERENCE_INACTIVE_READ_AVOIDED')))));save()
    (build/'BUILD.json').write_text(json.dumps(dict(actual_source=head,variant=variant,production_generated_sha256=SHA(production),instrumented_generated_sha256=SHA(instrumented),diagnostic_wrapper_exact_inverse=True,executable_sha256=SHA(exe.read_bytes()),unchanged_original_objects={v.name:SHA(v.read_bytes()) for v in objects if v.parent!=build},commands=commands),indent=2)+'\n',encoding='utf8')
    print(opt,variant,'MATCHING_READ_DIAGNOSTICS_NATIVE_AND_REFUSALS_PASS',flush=True)
  for opt in a.optimization:
   for variant in ['original','reference']:
    own=compiled[(opt,variant)];other='reference' if variant=='original' else 'original'
    for phase in ['initial','post']:
     for model in [1,2,3]:
      native_name=phase+'-'+str(model)+'.bin';foreign=compiled[(opt,other)]['build']/native_name
      raw=native_images[(opt,variant,phase,model)];other_raw=native_images[(opt,other,phase,model)]
      assert raw[:72]!=other_raw[:72] and raw[72:]==other_raw[72:]
      child=subprocess.run([str(own['exe']),phase,str(model),'cold_reject',str(foreign)],cwd=own['build'],capture_output=True,timeout=20)
      label='foreign-'+phase+'-'+str(model);(own['build']/(label+'.stdout')).write_bytes(child.stdout);(own['build']/(label+'.stderr')).write_bytes(child.stderr)
      assert child.returncode==0 and b'WORKSPACE_NATIVE_CORRUPTION_REFUSED_NO_MUTATION' in child.stdout
      q.setdefault('foreign_reference_refusals',[]).append(dict(optimization=opt,variant=variant,phase=phase,model=model,actual_foreign_sha256=SHA(other_raw),returncode=child.returncode));save()
 q['status']='ORIGINAL_REFERENCE_MATCHING_READ_IEEE_WITNESSES_DISTINCT_NATIVE_COLD_AND_CORRUPTION_COMPONENT_PASS_NO_PHYSICAL_QUALIFICATION';save();print(q['status'],flush=True)


if __name__=='__main__':main()
