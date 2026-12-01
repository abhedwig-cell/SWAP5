"""Compile both original tillage phase owners; no physical timestep or inputs."""
from pathlib import Path
import argparse,hashlib,json,os,shutil,struct,subprocess,sys,time
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
import original_tillage_initial_checkpoint as seam
import original_tillage_initial_state_probe as initial
import original_tillage_checkpoint as post
J=Path('C:/Users/Veldh012/swap5-coverage-evidence/J_windows_provider')
SHA=lambda b:hashlib.sha256(b).hexdigest()


def driver():
 text=initial.driver()
 text=text.replace('type('+seam.TYPE+') :: a,b,c,bad', 'type('+seam.TYPE+') :: a,b,c,bad\ntype('+post.TYPE+') :: event,event_copy')
 # Exercise both mutually exclusive state owners in the same original module.
 anchor='call hybrid_tillage_restore_initial(a,ok)\nif(.not.ok)error stop "Valid technical pre-event state refused"'
 lines=["if(trim(mode)/='cold_reject')then",'call hybrid_tillage_capture_post_event(event_copy,ok)',
        'if(ok)error stop "Post-event capture accepted pre-event private state"']
 for name in post.INTEGERS+('Max_Z_tillage',):lines.append('event%'+name+'=a%'+name)
 lines.append('event%iTill=2')
 for name in {**post.INTEGER_ARRAYS,**post.REAL_ARRAYS,**post.MATCH_ARRAYS}:
  if name in {**seam.INTEGER_ARRAYS,**seam.REAL_ARRAYS,**seam.MATCH_ARRAYS}:lines.append('event%'+name+'=a%'+name)
  else:lines.append('event%'+name+'=[1d0,2d0]')
 lines += ['call hybrid_tillage_restore_post_event(event,ok)','if(.not.ok)error stop "Composed post-event restore refused"',
           'call hybrid_tillage_capture_initial(c,ok)','if(ok)error stop "Initial capture accepted post-event private state"',
           'call hybrid_tillage_capture_post_event(event_copy,ok)','if(.not.ok)error stop "Composed post-event capture refused"']
 for name in post.INTEGERS+('Max_Z_tillage',):lines.append('if(event%'+name+'/=event_copy%'+name+')error stop "Composed post-event scalar mismatch"')
 for name in {**post.INTEGER_ARRAYS,**post.REAL_ARRAYS,**post.MATCH_ARRAYS}:lines.append('if(any(event%'+name+'/=event_copy%'+name+'))error stop "Composed post-event array mismatch"')
 lines += ["open(newunit=unit,file='post-state.bin',access='stream',form='unformatted',status='new')",
           "call hybrid_tillage_write_post_event(unit,repeat('a',64),event_copy,ok)",'close(unit)',
           'if(.not.ok)error stop "Composed post-event native write refused"',
           'call hybrid_tillage_restore_initial(a,ok)','if(.not.ok)error stop "Composed return to initial state refused"',
           'call hybrid_tillage_capture_post_event(event_copy,ok)','if(ok)error stop "Post-event capture accepted restored initial state"','end if']
 assert text.count(anchor)==1;text=text.replace(anchor,anchor+'\n'+'\n'.join(lines),1)
 anchor='if(.not.ok)error stop "Native write refused"'
 cross=["open(newunit=unit,file='post-state.bin',access='stream',form='unformatted',status='old')",
        "call hybrid_tillage_read_initial(unit,repeat('a',64),bad,ok)",'close(unit)',
        'if(ok)error stop "Initial codec accepted post-event stream"',
        "open(newunit=unit,file='state.bin',access='stream',form='unformatted',status='old')",
        "call hybrid_tillage_read_post_event(unit,repeat('a',64),event_copy,ok)",'close(unit)',
        'if(ok)error stop "Post-event codec accepted initial stream"',
        'call hybrid_tillage_capture_initial(c,ok)','if(.not.ok)error stop "Cross-phase native refusal damaged initial owner"',
        'call identical(b,c)',"write(*,'(a)')'ORIGINAL_TILLAGE_COMPOSED_PHASES_AND_CROSS_CODECS_PASS'"]
 assert text.count(anchor)==1;text=text.replace(anchor,anchor+'\n'+'\n'.join(cross),1)
 return text


def main():
 p=argparse.ArgumentParser();p.add_argument('--build-O0',type=Path);p.add_argument('--build-O2',type=Path);p.add_argument('--output',type=Path,required=True)
 p.add_argument('--reference-work',type=Path,default=J);p.add_argument('--compiler',type=Path)
 p.add_argument('--optimization',nargs='+',choices=['O0','O2'],default=['O0','O2']);a=p.parse_args()
 assert len(a.optimization)==len(set(a.optimization))
 provider=a.reference_work
 selected=[(opt,getattr(a,'build_'+opt)) for opt in a.optimization]
 assert all(build is not None for opt,build in selected)
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 assert not a.output.exists();a.output.mkdir()
 q=dict(status='RUNNING_ORIGINAL_PRIVATE_TILLAGE_STATE_COMPONENT_NOT_PHYSICAL_QUALIFICATION',actual_compiler_source=head,actual_generator_sha256=SHA(Path(seam.__file__).read_bytes()),new_reader_admission=False,full_tillage_functionality_qualified=False,scientific_input_invented=False,technical_state_vectors_are_not_physical_parameters=True,original_physical_routines_modified=False,model_executions=0,model_days=0,compiler_executions=0,link_executions=0,contexts=[])
 def save():(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
 save();prepared=json.loads((provider/'PREPARED.json').read_text())
 for n,d in prepared['provider_files'].items():assert SHA((provider/n).read_bytes())==d
 original=(provider/'build/swap-selected/tillage.f90').read_bytes();patched=seam.combined_source(original);assert SHA(original)==seam.ORIGINAL_SHA
 compiler=a.compiler or (Path('C:/msys64/ucrt64/bin/gfortran.exe') if os.name=='nt' else Path(shutil.which('gfortran')))
 assert SHA(compiler.read_bytes())==prepared['toolchain']['gfortran']['sha256']
 q.update(actual_compiler_sha256=SHA(compiler.read_bytes()),actual_original_provider_record_sha256=SHA((provider/'PREPARED.json').read_bytes()),selected_optimizations=a.optimization)
 for opt,build in selected:
  assert build.exists() and not list(build.iterdir());(build/'tillage.f90').write_bytes(patched);(build/'technical_driver.f90').write_text(driver())
  commands=[]
  flags=['-'+opt,'-fcheck=all','-ffree-line-length-none','-ffp-contract=off','-march=x86-64','-mtune=generic','-I.','-I'+str(provider/'build/swap-obj'),'-I'+str(provider/'build/ttutil-obj')]
  def run(cmd,kind):
   start=time.perf_counter();child=subprocess.run(list(map(str,cmd)),cwd=build,capture_output=True,timeout=45);tag=str(len(commands));(build/(tag+'.stdout')).write_bytes(child.stdout);(build/(tag+'.stderr')).write_bytes(child.stderr)
   commands.append(dict(command=list(map(str,cmd)),returncode=child.returncode,seconds=time.perf_counter()-start,kind=kind));q[kind+'_executions']=q.get(kind+'_executions',0)+1;save();child.check_returncode();return child
  run([compiler,*flags,'-c','tillage.f90'],'compiler');run([compiler,*flags,'-c','technical_driver.f90'],'compiler')
  objects=[build/'tillage.o' if f.name=='tillage.o' else f for f in sorted((provider/'build/swap-obj').glob('*.o')) if f.name!='swap_main.o']
  exe=build/'technical-state.exe';run([compiler,'-fcheck=all','-o',exe,build/'technical_driver.o',*objects,provider/'build/ttutil-obj/libttutil.a'],'link')
  child=run([exe],'technical_process');assert b'ORIGINAL_PRIVATE_TILLAGE_INITIAL_TECHNICAL_STATE_PASS' in child.stdout
  assert b'ORIGINAL_TILLAGE_COMPOSED_PHASES_AND_CROSS_CODECS_PASS' in child.stdout
  child=run([exe,'cold',build/'state.bin'],'technical_cold_process');assert b'ORIGINAL_PRIVATE_TILLAGE_COLD_STATE_EXACT' in child.stdout
  raw=(build/'state.bin').read_bytes();assert raw[:8]==b'SW5TIP01' and raw[8:72].decode()==seam.ORIGINAL_SHA and raw[72:136]==b'a'*64
  controls={'magic':b'X'+raw[1:],'source':raw[:8]+b'0'+raw[9:],'binding':raw[:72]+b'b'+raw[73:],'schema':raw[:136]+struct.pack('<i',2)+raw[140:],'allocation_bound':raw[:140]+struct.pack('<i',2147483647)+raw[144:],'nonfinite':raw[:168]+struct.pack('<d',float('nan'))+raw[176:],'truncated':raw[:-1],'trailer':raw+b'X'}
  for name,poison in controls.items():
   path=build/(name+'.bin');path.write_bytes(poison);child=run([exe,'cold_reject',path],'technical_negative_process');assert b'ORIGINAL_PRIVATE_TILLAGE_COLD_CORRUPTION_REFUSED_NO_MUTATION' in child.stdout
  q['contexts'].append(dict(optimization=opt,commands=commands,actual_source=head,original_source_sha256=SHA(original),generated_source_sha256=SHA(patched),executable_sha256=SHA(exe.read_bytes()),unchanged_original_objects={f.name:SHA(f.read_bytes()) for f in objects if f.parent!=build},deep_copy_and_failed_restore_no_mutation=True,undefined_inactive_matching_arrays_not_read_or_serialized=True,exact_cold_technical_state=True,actual_original_native_sha256=SHA(raw),actual_cold_corruption_refusals={name:SHA(value) for name,value in controls.items()},original_physical_timestep_calls=0));save();print(opt,'ORIGINAL_PRIVATE_STATE_COMPONENT_PASS_NO_PHYSICAL_TRAJECTORY',flush=True)
 q['status']=('TWO' if len(selected)==2 else 'ONE')+'_ORIGINAL_TILLAGE_PRE_POST_COMPOSED_STATE_COMPONENTS_PASS_NO_PHYSICAL_QUALIFICATION';save()


if __name__=='__main__':main()
