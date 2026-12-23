"""After-original-task1 IEEE invalid trap over the literal original physical SDK."""
import argparse,json,os,shutil,subprocess,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git,H
from tests.nomacro_science115.prepare import J,CASE

def main_source(raw):
 nl=b'\r\n' if b'\r\n' in raw else b'\n'
 edits=[(b'use MOD_swap_base, only: unit_log, unit_wrn, sw_animo'+nl,b'use, intrinsic :: ieee_exceptions, only: ieee_invalid, ieee_get_flag, ieee_set_flag, ieee_set_halting_mode'+nl),
        (b'integer              :: iTask'+nl,b'logical :: initial_invalid115'+nl),
        (b'!  Dynamic call to swap'+nl,b"call ieee_get_flag(ieee_invalid,initial_invalid115)"+nl+b"write(*,'(a,l1)') 'SCIENCE115_INITIAL_INVALID_FLAG ',initial_invalid115"+nl+b"call ieee_set_flag(ieee_invalid,.false.)"+nl+b"call ieee_set_halting_mode(ieee_invalid,.true.)"+nl+b"write(*,'(a)') 'SCIENCE115_DYNAMIC_INVALID_HALTING_ENABLED'"+nl+b'call flush(6)'+nl)]
 body=raw
 for anchor,extra in edits:assert body.count(anchor)==1;body=body.replace(anchor,anchor+extra,1)
 inverse=body
 for anchor,extra in reversed(edits):assert inverse.count(anchor+extra)==1;inverse=inverse.replace(anchor+extra,anchor,1)
 assert inverse==raw
 return body,dict(original_sha256=H(raw),generated_sha256=H(body),whole_inverse_exact=True,insertions=[dict(anchor=a.decode(),addition=b.decode()) for a,b in edits],initial_sticky_invalid_flag_observed_then_cleared_before_dynamic_halting=True,numeric_original_statements_changed=False)

def observe(cache,build,raw):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');assert not list(build.iterdir()) and not list(raw.iterdir());m=json.loads((cache/'MATERIALIZATION115.json').read_bytes());prepared=json.loads((J/'PREPARED.json').read_bytes());assert m['sdk_provider_files']==prepared['provider_files']
 for n,sha in m['sdk_provider_files'].items():assert H((J/n).read_bytes())==sha
 for n,row in m['retained_materialized'].items():assert H((cache/n).read_bytes())==row['sha256']
 compiler=Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(compiler.read_bytes())==m['compiler']['sha256'];original=(cache/'original_swap_main.f90').read_bytes();assert H(original)==m['original_main_sha256'];body,inverse=main_source(original);(build/'main115.f90').write_bytes(body);(raw/'ACTUAL_MAIN115.f90').write_bytes(body);(raw/'MAIN_INVERSE115.json').write_text(json.dumps(inverse,indent=2)+'\n')
 q=dict(status='BEFORE_ORIGINAL_GARDNER_SNOW_DYNAMIC_INVALID_OBSERVATION',actual_source=actor,original_negative_case=CASE,original_input_materialization=m,main_inverse=inverse,commands=[],compiler_calls=0,link_calls=0,diagnostic_model_children=0,production_component_compiles=0,old_full_qualification_periods_reexecuted=0,new_physical_qualification=False,source_level_physical_cause='NOT_ESTABLISHED',whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def save():(raw/'OBSERVATION115.json').write_text(json.dumps(q,indent=2)+'\n')
 def command(args,cwd,kind,timeout):
  row=dict(kind=kind,argv=list(map(str,args)),executable_sha256=H(Path(args[0]).read_bytes()),status='BEFORE_CHILD');q['commands'].append(row);q[kind]+=1;save();t=time.perf_counter()
  try:p=subprocess.run(row['argv'],cwd=cwd,capture_output=True,timeout=timeout);out,err,rc=p.stdout,p.stderr,p.returncode;censored=False
  except subprocess.TimeoutExpired as e:out,err,rc=e.stdout or b'',e.stderr or b'',None;censored=True
  i=str(len(q['commands']));(raw/(i+'.stdout')).write_bytes(out);(raw/(i+'.stderr')).write_bytes(err);row.update(status='CHILD_CENSORED' if censored else 'CHILD_RETURNED',returncode=rc,censored=censored,seconds=time.perf_counter()-t,stdout=dict(path=i+'.stdout',bytes=len(out),sha256=H(out)),stderr=dict(path=i+'.stderr',bytes=len(err),sha256=H(err)));save();return rc,out,err
 save()
 try:
  flags=['-O0','-g','-fbacktrace','-cpp','-Dlinux','-finit-local-zero','-ffree-line-length-none','-fallow-argument-mismatch',*prepared['floating_point_profile']['flags'],'-I'+str(J/'build/swap-obj'),'-I'+str(J/'build/ttutil-obj')]
  rc,_,_=command([compiler,*flags,'-c','main115.f90'],build,'compiler_calls',45);assert rc==0
  objects=[];bindings={}
  for p in sorted((J/'build/swap-obj').glob('*.o')):
   selected=build/'main115.o' if p.name=='swap_main.o' else cache/'swap_csv_output.o' if p.name=='swap_csv_output.o' else p;objects.append(selected);bindings[str(selected)]=H(selected.read_bytes())
  assert len(objects)==63;q['actual_prelink_object_sha256']=bindings;q['actual_ttutil_sha256']=H((J/'build/ttutil-obj/libttutil.a').read_bytes());save();exe=build/'original-invalid115.exe';rc,_,_=command([compiler,'-g','-fbacktrace','-o',exe,*objects,J/'build/ttutil-obj/libttutil.a'],build,'link_calls',45);assert rc==0
  work=raw/'original-case';work.mkdir()
  for p in (cache/'case').rglob('*'):
   if p.is_file():dest=work/p.relative_to(cache/'case');dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(p.read_bytes())
  rc,out,err=command([exe,'./swap.swp'],work,'diagnostic_model_children',30);q.update(status='ACTUAL_ORIGINAL_GARDNER_SNOW_FIRST_DYNAMIC_INVALID_OBSERVATION_RETAINED_NOT_PHYSICAL_CAUSE_QUALIFICATION',actual_diagnostic_executable_sha256=H(exe.read_bytes()),after_original_task1_marker_observed=b'SCIENCE115_DYNAMIC_INVALID_HALTING_ENABLED' in out,actual_SIGFPE_observed=b'SIGFPE' in err,original_normal_completion_observed=b'Swap normal completion!' in out)
  for n,row in m['retained_materialized'].items():
   if n.startswith('case/'):assert H((work/n[len('case/'):]).read_bytes())==row['sha256']
 except BaseException as e:q.update(status='OBSERVATION115_FAILURE_RETAINED_NO_PHYSICAL_QUALIFICATION',exception=type(e).__name__,reason=str(e),traceback=traceback.format_exc());raise
 finally:save()
 for n,sha in m['sdk_provider_files'].items():assert H((J/n).read_bytes())==sha
 print(json.dumps({k:q[k] for k in ['status','compiler_calls','link_calls','diagnostic_model_children','production_component_compiles','after_original_task1_marker_observed','actual_SIGFPE_observed','source_level_physical_cause']}));return q

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--build',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);a=p.parse_args();observe(a.cache,a.build,a.raw)
