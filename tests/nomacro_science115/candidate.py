"""One affected HeadCalc candidate over the exact original mixed SDK and inputs."""
import argparse,json,subprocess,sys,time,traceback
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from tests.nomacro_science71.git_bytes import git,H
from tests.nomacro_science115.prepare import J,CASE
from tests.nomacro_science115.finite_source import render

def run(cache,parent,first_raw,matrix_parent,matrix_raw,build,raw,seed=False):
 actor=git('rev-parse','HEAD').decode().strip();assert not git('status','--porcelain');assert not list(build.iterdir()) and not list(raw.iterdir());m=json.loads((cache/'MATERIALIZATION115.json').read_bytes());first=json.loads((first_raw/'OBSERVATION115.json').read_bytes());matrix=json.loads((matrix_raw/'MATRIX_OBSERVATION115.json').read_bytes());assert first['actual_SIGFPE_observed'] and matrix['actual_SIGFPE_observed'];main=parent/'main115.o';wrapper=matrix_parent/'matrix115.o';assert H(main.read_bytes())==first['actual_prelink_object_sha256'][str(main)] and H(wrapper.read_bytes())==matrix['actual_prelink_object_sha256'][str(wrapper)]
 for n,sha in m['sdk_provider_files'].items():assert H((J/n).read_bytes())==sha
 for n,row in m['retained_materialized'].items():assert H((cache/n).read_bytes())==row['sha256']
 if seed:
  from tests.nomacro_science115.seed_source import render as selected_render
 else:selected_render=render
 original=(J/'build/swap-selected/headcalc.f90').read_bytes();body,inverse=selected_render(original);(build/'headcalc.f90').write_bytes(body);(raw/'ACTUAL_CANDIDATE_HEADCALC115.f90').write_bytes(body);(raw/'COMPLETE_NUMERICAL_INVERSE115.json').write_text(json.dumps(inverse,indent=2)+'\n');compiler=Path('C:/msys64/ucrt64/bin/gfortran.exe');assert H(compiler.read_bytes())==m['compiler']['sha256'];prepared=json.loads((J/'PREPARED.json').read_bytes());q=dict(status='BEFORE_EXPLICIT_FINITE_TRIAL_REJECTION_CANDIDATE115',actual_source=actor,original_negative_case=CASE,actual_retained_materialization=m,complete_numerical_inverse=inverse,residual_predictor_selected=seed,commands=[],affected_HeadCalc_compiles=0,actual_links=0,candidate_model_children=0,original_B1_thermal_compiles=0,unchanged_production_components_compiled=0,source_physical_laws_changed=False,new_physical_qualification=False,production_default_selected=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 def save():(raw/'CANDIDATE115.json').write_text(json.dumps(q,indent=2)+'\n')
 def child(args,cwd,kind,timeout):
  row=dict(kind=kind,argv=list(map(str,args)),executable_sha256=H(Path(args[0]).read_bytes()),status='BEFORE_CHILD');q['commands'].append(row);q[kind]+=1;save();t=time.perf_counter()
  try:p=subprocess.run(row['argv'],cwd=cwd,capture_output=True,timeout=timeout);out,err,rc=p.stdout,p.stderr,p.returncode;censored=False
  except subprocess.TimeoutExpired as e:out,err,rc=e.stdout or b'',e.stderr or b'',None;censored=True
  i=str(len(q['commands']));(raw/(i+'.stdout')).write_bytes(out);(raw/(i+'.stderr')).write_bytes(err);row.update(status='CHILD_CENSORED' if censored else 'CHILD_RETURNED',returncode=rc,censored=censored,seconds=time.perf_counter()-t,stdout=dict(path=i+'.stdout',bytes=len(out),sha256=H(out)),stderr=dict(path=i+'.stderr',bytes=len(err),sha256=H(err)));save();return rc,out,err
 save()
 try:
  flags=['-O2','-cpp','-Dlinux','-finit-local-zero','-ffree-line-length-none','-fallow-argument-mismatch',*prepared['floating_point_profile']['flags'],'-I'+str(J/'build/swap-obj'),'-I'+str(J/'build/ttutil-obj')];rc,_,_=child([compiler,*flags,'-c','headcalc.f90'],build,'affected_HeadCalc_compiles',45);assert rc==0
  objects=[]
  for p in sorted((J/'build/swap-obj').glob('*.o')):objects.append(main if p.name=='swap_main.o' else cache/'swap_csv_output.o' if p.name=='swap_csv_output.o' else build/'headcalc.o' if p.name=='headcalc.o' else p)
  assert len(objects)==63;objects.append(wrapper);q['actual_prelink_object_sha256']={str(p):H(p.read_bytes()) for p in objects};q['actual_ttutil_sha256']=H((J/'build/ttutil-obj/libttutil.a').read_bytes());save();exe=build/'finite-trial-candidate115.exe';rc,_,_=child([compiler,'-g','-fbacktrace','-Wl,--wrap=tridag_','-o',exe,*objects,J/'build/ttutil-obj/libttutil.a'],build,'actual_links',45);assert rc==0
  work=raw/'original-case';work.mkdir()
  for p in (cache/'case').rglob('*'):
   if p.is_file():dest=work/p.relative_to(cache/'case');dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(p.read_bytes())
  rc,out,err=child([exe,'./swap.swp'],work,'candidate_model_children',30);stream=work/'tridag-entries115.bin';q.update(status='EXPLICIT_FINITE_TRIAL_REJECTION_CANDIDATE115_OBSERVATION_RETAINED_NOT_SCIENTIFIC_PASS',actual_candidate_executable_sha256=H(exe.read_bytes()),after_original_task1_marker_observed=b'SCIENCE115_DYNAMIC_INVALID_HALTING_ENABLED' in out,actual_SIGFPE_observed=b'SIGFPE' in err,original_normal_completion_observed=b'Swap normal completion!' in out,actual_nonfinite_trial_rejection_markers=out.count(b'SCIENCE115_NONFINITE_TRIAL_REJECTED'),matrix_stream=dict(bytes=stream.stat().st_size,sha256=H(stream.read_bytes())))
  for n,row in m['retained_materialized'].items():
   if n.startswith('case/'):assert H((work/n[len('case/'):]).read_bytes())==row['sha256']
 except BaseException as e:q.update(status='CANDIDATE115_FAILURE_RETAINED_NOT_SCIENTIFIC_PASS',exception=type(e).__name__,reason=str(e),traceback=traceback.format_exc());raise
 finally:save()
 for n,sha in m['sdk_provider_files'].items():assert H((J/n).read_bytes())==sha
 print(json.dumps({k:q[k] for k in ['status','affected_HeadCalc_compiles','actual_links','candidate_model_children','actual_SIGFPE_observed','original_normal_completion_observed','actual_nonfinite_trial_rejection_markers','matrix_stream']}));return q

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--parent',type=Path,required=True);p.add_argument('--first-raw',type=Path,required=True);p.add_argument('--matrix-parent',type=Path,required=True);p.add_argument('--matrix-raw',type=Path,required=True);p.add_argument('--build',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--seed',action='store_true');a=p.parse_args();run(a.cache,a.parent,a.first_raw,a.matrix_parent,a.matrix_raw,a.build,a.raw,a.seed)
