"""Actual named/inline boundary-unit pairs on the selected unchanged hosts."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'tests/nomacro_scheduled_subsurface'),str(R/'app/hybrid_water')]
from explicit_bottom9_runtime import m
from boundary_unit50_public import controls as public_controls
H=lambda raw:hashlib.sha256(raw).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for name in ('inputs','reference-work','build','output'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--expected-head',required=True)
 a=p.parse_args();git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert head==a.expected_head
 assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 assert a.build.is_dir() and not list(a.build.iterdir());a.output.mkdir()
 q=dict(status='RUNNING_BOUNDARY_UNIT50_BASE_PAIRS_NOT_ADMITTED',actual_source=head,controller_sha256=H(Path(__file__).read_bytes()),optimization=a.optimization,contexts=[],pairs=[],commands=[],old_full_periods_reexecuted=0,new_full35day_periods_selected=0,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n');save()
 def run(command,label):
  item=dict(command=list(map(str,command)),role=label);start=time.perf_counter()
  try:
   with (a.output/(label+'.stdout')).open('xb') as stdout,(a.output/(label+'.stderr')).open('xb') as stderr:
    child=subprocess.run(item['command'],cwd=R,stdout=stdout,stderr=stderr,timeout=300)
   item['returncode']=child.returncode
  except subprocess.TimeoutExpired:item['censored_seconds']=300;raise
  finally:item['seconds']=time.perf_counter()-start;q['commands'].append(item);save()
  child.check_returncode()
 try:
  for kind in ('water','cde','age'):
   pair=[]
   for mode in ('bbc','inline'):
    inputs=a.inputs/(kind+'-'+mode);project=m.e.load(inputs,original_output=True,time_step_policy='original-adaptive-day-seed-v1')
    label='c'+str(len(q['contexts']));bundle=a.build/label/'b';profile=a.output/label
    item=dict(kind=kind,mode=mode,profile=str(profile),bundle=str(bundle),status='RUNNING_NOT_QUALIFIED');q['contexts'].append(item);save()
    run([sys.executable,'-B',R/'tools/solute/run_water.py','--model',project.model,'--experimental-project',inputs,'--original-output','--experimental-time-step-policy',project.time_step_policy,'--reference-work',a.reference_work,'--build-only','--donor-opt',a.optimization,'--kernel-opt',a.optimization,'--output',bundle],label+'-build')
    run([sys.executable,'-B',R/'tests/nomacro_drainage/boundary_unit50_runtime.py','--input',inputs,'--reference-work',a.reference_work,'--bundle',bundle,'--binary-producer',head,'--optimization',a.optimization,'--output',profile],label+'-prefix')
    result=json.loads((profile/'RESULT.json').read_bytes());assert result['status']=='BOUNDARY_UNIT50_THREE_DAY_PHYSICAL_DECIMAL_BUDGET_EXACT_NATIVE_OWN_COLD_AND_USER_OUTPUT_PASS_NOT_ADMITTED'
    item.update(status=result['status'],actual_BUILD_sha256=H((bundle/'BUILD.json').read_bytes()),profile_RESULT_sha256=H((profile/'RESULT.json').read_bytes()),budgets=result['independent_primary_budget']);save();pair.append(profile)
   values=[m.physical(m.rows(path/'trajectory')) for path in pair]
   assert values[0]==values[1],('Changed physical observations between actual boundary units',kind)
   for index,profile in enumerate(pair):
    q['contexts'][-2+index]['public']=public_controls(profile,pair[1-index],a.reference_work,a.output/(kind+'-'+str(index)+'p'));save()
   q['pairs'].append(dict(kind=kind,days=3,all_physical_observations_exact=True,native_input_bindings_kept_distinct=True,named_profile=str(pair[0]),inline_profile=str(pair[1])));save()
   print('CURRENT_BOUNDARY_UNIT50_ACTUAL_PAIR_PASS',kind,a.optimization,flush=True)
  q.update(status='BOUNDARY_UNIT50_THREE_BASE_PAIRS_SIX_CURRENT_PREFIXES_AND_OWN_COLD_PASS_NOT_ADMITTED',actual_primary_days=18,actual_own_cold_windows=6,public_endpoints=24,early_foreign_binding_refusals=6)
 except Exception as error:q.update(status='FAILED_BOUNDARY_UNIT50_BASE_PAIRS_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:save()
 print(q['status'],a.optimization,flush=True)


if __name__=='__main__':main()
