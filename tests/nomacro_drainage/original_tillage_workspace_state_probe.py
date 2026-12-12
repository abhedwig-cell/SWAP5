"""Fresh original-module tillage workspace/native tests; no physical timestep."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,os,shutil,struct,subprocess,sys,time
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
import original_tillage_workspace_checkpoint as seam
import original_tillage_initial_checkpoint as initial
import original_tillage_checkpoint as post
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
SHA=lambda raw:hashlib.sha256(raw).hexdigest()
OLD='637e75151e31f6b8c06efcf037be78dcf8848868'


def driver():
 lines=['program workspace_contract','use MOD_tillage','use MOD_swap_base, only: swtill',
 'use MOD_grid, only: NumLay,NumNod','use,intrinsic::ieee_arithmetic,only:ieee_value,ieee_quiet_nan',
 'implicit none','type('+initial.TYPE+'):: a,b,initial_bad',
 'type('+post.TYPE+'):: event,event_copy,event_bad','logical::ok','integer::i,model,unit',
 'character(len=32)::phase,mode,argument','character(len=1024)::filename',
 'call get_command_argument(1,phase)','call get_command_argument(2,argument)','read(argument,*)model',
 'call get_command_argument(3,mode)','call get_command_argument(4,filename)',
 'if(model<1.or.model>3)error stop "model"','NumLay=3;NumNod=3;swtill=1',
 '! Technical vectors only; no project, density input or physical timestep.',
 'a%Ntill=2;a%iTill=1;a%Ntypes=2;a%i_n_model=model;a%iRedist=2',
 'a%MaxNumSoilHo=2;a%MaxNumSoilCP=2;a%Max_Z_tillage=2d0']
 for name in initial.INTEGER_ARRAYS:lines.append('a%'+name+'=[1,2]')
 for name,size in initial.REAL_ARRAYS.items():lines.append('a%'+name+'=[(dble(i),i=1,a%'+size+')]')
 lines.append('if(model==3)then')
 for name,size in initial.MATCH_ARRAYS.items():lines.append('a%'+name+'=[(dble(i),i=1,a%'+size+')]')
 lines.append('end if')
 for name in post.INTEGERS+('Max_Z_tillage',):lines.append('event%'+name+'=a%'+name)
 lines.append('event%iTill=2')
 for name in {**post.INTEGER_ARRAYS,**post.REAL_ARRAYS}:
  if name in {**initial.INTEGER_ARRAYS,**initial.REAL_ARRAYS}:lines.append('event%'+name+'=a%'+name)
  else:lines.append('event%'+name+'=[1d0,2d0]')
 lines.append('if(model==3)then')
 for name in post.MATCH_ARRAYS:
  lines.append('event%'+name+('=a%'+name if name in initial.MATCH_ARRAYS else '=[1d0,2d0]'))
 lines += ['end if',"if(trim(phase)=='initial')then"]
 for phase,typ,expected,actual,bad,suffix in [('initial',initial.TYPE,'a','b','initial_bad','initial'),('post',post.TYPE,'event','event_copy','event_bad','post_event')]:
  if phase=='post':lines.append("else if(trim(phase)=='post')then")
  restore='hybrid_tillage_restore_'+suffix;capture='hybrid_tillage_capture_'+suffix
  reader='hybrid_tillage_read_'+suffix;writer='hybrid_tillage_write_'+suffix
  lines += ["if(trim(mode)=='cold')then",
   "open(newunit=unit,file=trim(filename),access='stream',form='unformatted',status='old')",
   'call '+reader+"(unit,repeat('a',64),"+bad+',ok)','close(unit)',
   'if(.not.ok)error stop "fresh cold native read"','call '+restore+'('+bad+',ok)',
   'if(.not.ok)error stop "fresh cold restore"','else',
   'call '+restore+'('+expected+',ok)','if(.not.ok)error stop "warm restore"','end if',
   'if(.not.hybrid_tillage_workspace_allocated())error stop "incomplete original workspace topology"',
   'call '+capture+'('+actual+',ok)','if(.not.ok)error stop "capture"',
   'call equal_'+phase+'('+expected+','+actual+')']
  opposite='hybrid_tillage_capture_'+('post_event(event_bad' if phase=='initial' else 'initial(initial_bad')
  lines += ['call '+opposite+',ok)','if(ok)error stop "opposite phase accepted"',
   "if(trim(mode)=='cold_reject')then",
   "open(newunit=unit,file=trim(filename),access='stream',form='unformatted',status='old')",
   'call '+reader+"(unit,repeat('a',64),"+bad+',ok)','close(unit)',
   'if(ok)error stop "corrupt stream accepted"',
   'call '+capture+'('+actual+',ok)','if(.not.ok)error stop "refused read damaged state"',
   'call equal_'+phase+'('+expected+','+actual+')',
   'if(.not.hybrid_tillage_workspace_allocated())error stop "refusal damaged workspace"',
   "write(*,'(a)')'WORKSPACE_NATIVE_CORRUPTION_REFUSED_NO_MUTATION'",'stop','end if',
   bad+'='+expected,bad+'%schema=2','call '+restore+'('+bad+',ok)',
   'if(ok)error stop "invalid schema restore accepted"',
   'call '+capture+'('+actual+',ok)','if(.not.ok)error stop "invalid restore damaged state"',
   'call equal_'+phase+'('+expected+','+actual+')','if(model/=3)then',bad+'='+expected]
  matching=initial.MATCH_ARRAYS if phase=='initial' else post.MATCH_ARRAYS
  for name in matching:
   lines += ['allocate('+bad+'%'+name+'(2))',bad+'%'+name+'=ieee_value(0d0,ieee_quiet_nan)']
  lines += ['call '+restore+'('+bad+',ok)','if(ok)error stop "noncanonical inactive payload accepted"',
   'call '+capture+'('+actual+',ok)','if(.not.ok)error stop "inactive payload refusal damaged state"',
   'call equal_'+phase+'('+expected+','+actual+')','end if',
   "if(trim(mode)=='cold')filename=trim(filename)//'.cold.bin'",
   "open(newunit=unit,file=trim(filename),access='stream',form='unformatted',status='new')",
   'call '+writer+"(unit,repeat('a',64),"+actual+',ok)','close(unit)',
   'if(.not.ok)error stop "native write"',
   'if(.not.hybrid_tillage_workspace_allocated())error stop "workspace lost"']
 lines += ['else','error stop "phase"','end if',"write(*,'(a)')'ORIGINAL_TILLAGE_COMPLETE_WORKSPACE_DEFINED_STATE_NATIVE_PASS'",'contains']
 for label,typ,arrays,matching in [('initial',initial.TYPE,{**initial.INTEGER_ARRAYS,**initial.REAL_ARRAYS},initial.MATCH_ARRAYS),('post',post.TYPE,{**post.INTEGER_ARRAYS,**post.REAL_ARRAYS},post.MATCH_ARRAYS)]:
  lines += ['subroutine equal_'+label+'(x,y)','type('+typ+'),intent(in)::x,y']
  for name in post.INTEGERS+('Max_Z_tillage',):lines.append('if(x%'+name+'/=y%'+name+')error stop "scalar '+name+'"')
  for name in arrays:
   lines += ['if(.not.allocated(x%'+name+').or..not.allocated(y%'+name+'))error stop "missing defined array"',
    'if(size(x%'+name+')/=size(y%'+name+'))error stop "defined shape"',
    'if(any(x%'+name+'/=y%'+name+'))error stop "defined array '+name+'"']
  lines.append('if(x%i_n_model==3)then')
  for name in matching:
   lines += ['if(.not.allocated(x%'+name+').or..not.allocated(y%'+name+'))error stop "missing active matching"',
    'if(size(x%'+name+')/=size(y%'+name+'))error stop "matching shape"',
    'if(any(x%'+name+'/=y%'+name+'))error stop "matching value"']
  lines.append('else')
  for name in matching:lines.append('if(allocated(x%'+name+').or.allocated(y%'+name+'))error stop "inactive matching serialized"')
  lines += ['end if','end subroutine']
 return '\n'.join(lines+['end program'])+'\n'


def expected_native(phase,model):
 raw=(b'SW5TIP01' if phase=='initial' else b'SW5TIL01')+post.ORIGINAL_SHA.encode()+b'a'*64
 raw+=struct.pack('<8id',1,2,1 if phase=='initial' else 2,2,model,2,2,2,2.0)
 for _ in range(4):raw+=struct.pack('<2i',1,2)
 for length in [3,2,2,2,2,2]+([] if phase=='initial' else [2,2,2]):raw+=struct.pack('<'+'d'*length,*range(1,length+1))
 if model==3:
  for _ in range(2 if phase=='initial' else 5):raw+=struct.pack('<2d',1,2)
 return raw


def main():
 p=argparse.ArgumentParser()
 p.add_argument('--build-O0',type=Path);p.add_argument('--build-O2',type=Path)
 p.add_argument('--output',type=Path,required=True);p.add_argument('--reference-work',type=Path,required=True)
 p.add_argument('--optimization',nargs='+',choices=['O0','O2'],default=['O0','O2']);p.add_argument('--compiler',type=Path)
 a=p.parse_args();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip()
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 assert len(a.optimization)==len(set(a.optimization));a.output.mkdir()
 provider=a.reference_work;prepared=json.loads((provider/'PREPARED.json').read_bytes())
 for name,digest in prepared['provider_files'].items():assert SHA((provider/name).read_bytes())==digest
 compiler=a.compiler or (Path('C:/msys64/ucrt64/bin/gfortran.exe') if os.name=='nt' else Path(shutil.which('gfortran')))
 assert SHA(compiler.read_bytes())==prepared['toolchain']['gfortran']['sha256']
 original=(provider/'build/swap-selected/tillage.f90').read_bytes();generated=seam.source(original)
 q=dict(status='RUNNING_COMPONENT_NOT_PHYSICAL_QUALIFICATION',actual_source=head,actual_original_sha256=SHA(original),actual_generator_sha256=SHA(Path(seam.__file__).read_bytes()),actual_controller_sha256=SHA(Path(__file__).read_bytes()),original_provider_record_sha256=SHA((provider/'PREPARED.json').read_bytes()),actual_compiler_sha256=SHA(compiler.read_bytes()),generated_sha256=SHA(generated),compiler_executions=0,link_executions=0,model_executions=0,model_days=0,technical_vectors_not_scientific_parameters=True,original_physical_bodies_and_old_codecs_literal=True,contexts=[])
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8')
 save()
 with ExitStack() as stack:
  previous=Archive(GitArchiveSource(R,OLD),'ORIGINAL_TILLAGE_COMPOSED32_WINDOWS_RAW_V2',stack)
  for opt in a.optimization:
   build=getattr(a,'build_'+opt);assert build.is_dir() and not list(build.iterdir())
   (build/'tillage.f90').write_bytes(generated);(build/'technical_driver.f90').write_text(driver(),encoding='utf8',newline='\n')
   flags=['-'+opt,'-fcheck=all','-ffree-line-length-none','-ffp-contract=off','-march=x86-64','-mtune=generic','-I.','-I'+str(provider/'build/swap-obj'),'-I'+str(provider/'build/ttutil-obj')]
   commands=[]
   def run(command,kind,cwd=build):
    start=time.perf_counter();child=subprocess.run(list(map(str,command)),cwd=cwd,capture_output=True,timeout=45)
    prefix='command-'+str(len(commands));(build/(prefix+'.stdout')).write_bytes(child.stdout);(build/(prefix+'.stderr')).write_bytes(child.stderr)
    commands.append(dict(command=list(map(str,command)),kind=kind,cwd=str(cwd),returncode=child.returncode,seconds=time.perf_counter()-start,stdout=prefix+'.stdout',stderr=prefix+'.stderr'))
    q[kind+'_executions']=q.get(kind+'_executions',0)+1;save();child.check_returncode();return child
   run([compiler,*flags,'-c','tillage.f90'],'compiler');run([compiler,*flags,'-c','technical_driver.f90'],'compiler')
   objects=[build/'tillage.o' if f.name=='tillage.o' else f for f in sorted((provider/'build/swap-obj').glob('*.o')) if f.name!='swap_main.o']
   exe=build/('technical-state.exe' if os.name=='nt' else 'technical-state')
   run([compiler,'-fcheck=all','-o',exe,build/'technical_driver.o',*objects,provider/'build/ttutil-obj/libttutil.a'],'link')
   for phase in ['initial','post']:
    for model in [1,2,3]:
     native=build/(phase+'-'+str(model)+'.bin');args=[exe,phase,str(model)]
     warm=run([*args,'warm',native],'technical_warm');assert b'ORIGINAL_TILLAGE_COMPLETE_WORKSPACE_DEFINED_STATE_NATIVE_PASS' in warm.stdout
     cold=run([*args,'cold',native],'technical_cold');assert b'ORIGINAL_TILLAGE_COMPLETE_WORKSPACE_DEFINED_STATE_NATIVE_PASS' in cold.stdout
     raw=native.read_bytes();assert raw==expected_native(phase,model)==Path(str(native)+'.cold.bin').read_bytes()
     if model==3:assert raw==previous.get('builds/'+opt+('/state.bin' if phase=='initial' else '/post-state.bin'))
     controls={'magic':b'X'+raw[1:],'source':raw[:8]+b'0'+raw[9:],'binding':raw[:72]+b'b'+raw[73:],'schema':raw[:136]+struct.pack('<i',2)+raw[140:],'allocation_bound':raw[:140]+struct.pack('<i',2147483647)+raw[144:],'nonfinite':raw[:168]+struct.pack('<d',float('nan'))+raw[176:],'truncated':raw[:-1],'trailer':raw+b'X'}
     for name,poison in controls.items():
      path=build/(phase+'-'+str(model)+'-'+name+'.bin');path.write_bytes(poison)
      child=run([*args,'cold_reject',path],'technical_negative');assert b'WORKSPACE_NATIVE_CORRUPTION_REFUSED_NO_MUTATION' in child.stdout
     q['contexts'].append(dict(optimization=opt,phase=phase,original_i_n_model=model,NumLay=3,live_MaxNumSoilHo=2,actual_source=head,native_bytes=len(raw),native_sha256=SHA(raw),fresh_cold_exact=True,independent_explicit_native_layout_exact=True,model3_previous_genuine_native_exact=model==3,corruption_refusals={k:SHA(v) for k,v in controls.items()},noncanonical_inactive_payload_refused=model!=3));save()
   (build/'BUILD.json').write_text(json.dumps(dict(actual_source=head,generated_sha256=SHA(generated),executable_sha256=SHA(exe.read_bytes()),unchanged_original_objects={p.name:SHA(p.read_bytes()) for p in objects if p.parent!=build},commands=commands),indent=2)+'\n',encoding='utf8')
   print(opt,'FRESH_BOTH_PHASES_THREE_MODELS_WORKSPACE_NATIVE_AND_REFUSALS_PASS',flush=True)
 q['status']='ORIGINAL_TILLAGE_COMPLETE_WORKSPACE_BOTH_PHASES_THREE_MODELS_NATIVE_COLD_AND_CORRUPTION_COMPONENT_PASS_NO_PHYSICAL_QUALIFICATION';save();print(q['status'],flush=True)


if __name__=='__main__':main()
