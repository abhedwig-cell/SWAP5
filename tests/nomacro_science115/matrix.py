"""Capture actual original TRIDAG input representations before the real call."""
import argparse,json,os,subprocess,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git,H
from tests.nomacro_science115.prepare import J,CASE

def run(cache,parent,first_raw,build,raw):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');assert not list(build.iterdir()) and not list(raw.iterdir());m=json.loads((cache/'MATERIALIZATION115.json').read_bytes());first=json.loads((first_raw/'OBSERVATION115.json').read_bytes());assert first['actual_SIGFPE_observed'] and first['after_original_task1_marker_observed'] and first['compiler_calls']==first['link_calls']==first['diagnostic_model_children']==1
 for n,sha in m['sdk_provider_files'].items():assert H((J/n).read_bytes())==sha
 for n,row in m['retained_materialized'].items():assert H((cache/n).read_bytes())==row['sha256']
 main=parent/'main115.o';assert H(main.read_bytes())==first['actual_prelink_object_sha256'][str(main)];source=(R/'tests/nomacro_science115/matrix115.f90').read_bytes();(build/'matrix115.f90').write_bytes(source);(raw/'ACTUAL_MATRIX_OBSERVER115.f90').write_bytes(source);compiler=Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(compiler.read_bytes())==m['compiler']['sha256'];prepared=json.loads((J/'PREPARED.json').read_bytes());q=dict(status='BEFORE_ORIGINAL_TRIDAG_INPUT_CAPTURE115',actual_source=actor,original_negative_case=CASE,first_observation_source=first['actual_source'],first_observation_sha256=H((first_raw/'OBSERVATION115.json').read_bytes()),actual_reused_main_sha256=H(main.read_bytes()),matrix_observer_source_sha256=H(source),commands=[],neutral_observer_compiles=0,actual_links=0,diagnostic_model_children=0,production_component_compiles=0,original_thermal_hydraulic_objects_changed=False,original_full_qualification_periods_reexecuted=0,new_physical_qualification=False,source_level_physical_cause='NOT_ESTABLISHED',whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def save():(raw/'MATRIX_OBSERVATION115.json').write_text(json.dumps(q,indent=2)+'\n')
 def child(args,cwd,kind,timeout):
  row=dict(kind=kind,argv=list(map(str,args)),executable_sha256=H(Path(args[0]).read_bytes()),status='BEFORE_CHILD');q['commands'].append(row);q[kind]+=1;save();t=time.perf_counter()
  try:p=subprocess.run(row['argv'],cwd=cwd,capture_output=True,timeout=timeout);out,err,rc=p.stdout,p.stderr,p.returncode;censored=False
  except subprocess.TimeoutExpired as e:out,err,rc=e.stdout or b'',e.stderr or b'',None;censored=True
  i=str(len(q['commands']));(raw/(i+'.stdout')).write_bytes(out);(raw/(i+'.stderr')).write_bytes(err);row.update(status='CHILD_CENSORED' if censored else 'CHILD_RETURNED',returncode=rc,censored=censored,seconds=time.perf_counter()-t,stdout=dict(path=i+'.stdout',bytes=len(out),sha256=H(out)),stderr=dict(path=i+'.stderr',bytes=len(err),sha256=H(err)));save();return rc,out,err
 save()
 try:
  flags=['-O0','-g','-fbacktrace','-ffree-line-length-none',*prepared['floating_point_profile']['flags'],'-I'+str(J/'build/swap-obj')];rc,_,_=child([compiler,*flags,'-c','matrix115.f90'],build,'neutral_observer_compiles',45);assert rc==0
  objects=[]
  for p in sorted((J/'build/swap-obj').glob('*.o')):objects.append(main if p.name=='swap_main.o' else cache/'swap_csv_output.o' if p.name=='swap_csv_output.o' else p)
  assert len(objects)==63;objects.append(build/'matrix115.o');q['actual_prelink_object_sha256']={str(p):H(p.read_bytes()) for p in objects};q['actual_ttutil_sha256']=H((J/'build/ttutil-obj/libttutil.a').read_bytes());save();exe=build/'original-matrix115.exe';rc,_,_=child([compiler,'-g','-fbacktrace','-Wl,--wrap=tridag_','-o',exe,*objects,J/'build/ttutil-obj/libttutil.a'],build,'actual_links',45);assert rc==0
  work=raw/'original-case';work.mkdir()
  for p in (cache/'case').rglob('*'):
   if p.is_file():dest=work/p.relative_to(cache/'case');dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(p.read_bytes())
  rc,out,err=child([exe,'./swap.swp'],work,'diagnostic_model_children',30);stream=work/'tridag-entries115.bin';q.update(status='ACTUAL_ORIGINAL_TRIDAG_INPUT_CAPTURE115_RETAINED_NOT_PHYSICAL_CAUSE_QUALIFICATION',actual_diagnostic_executable_sha256=H(exe.read_bytes()),after_original_task1_marker_observed=b'SCIENCE115_DYNAMIC_INVALID_HALTING_ENABLED' in out,actual_SIGFPE_observed=b'SIGFPE' in err,original_normal_completion_observed=b'Swap normal completion!' in out,matrix_stream=dict(bytes=stream.stat().st_size,sha256=H(stream.read_bytes())))
  for n,row in m['retained_materialized'].items():
   if n.startswith('case/'):assert H((work/n[len('case/'):]).read_bytes())==row['sha256']
 except BaseException as e:q.update(status='MATRIX115_OBSERVER_FAILURE_RETAINED_NOT_PHYSICAL_QUALIFICATION',exception=type(e).__name__,reason=str(e),traceback=traceback.format_exc());raise
 finally:save()
 for n,sha in m['sdk_provider_files'].items():assert H((J/n).read_bytes())==sha
 print(json.dumps({k:q[k] for k in ['status','neutral_observer_compiles','actual_links','diagnostic_model_children','production_component_compiles','after_original_task1_marker_observed','actual_SIGFPE_observed','matrix_stream']}));return q

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--parent',type=Path,required=True);p.add_argument('--first-raw',type=Path,required=True);p.add_argument('--build',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);a=p.parse_args();run(a.cache,a.parent,a.first_raw,a.build,a.raw)
