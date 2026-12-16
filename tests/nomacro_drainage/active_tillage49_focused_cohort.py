"""Draft targeted current depth semantics, native guards and public transactions."""
from pathlib import Path
import argparse,hashlib,json,shutil,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from active_tillage49_host_science import observe
from active_tillage49_compiled_refusals import controls as compiled
from active_tillage49_transactions import controls as transactions
from active_tillage48_public_refusals import controls as early
H=lambda b:hashlib.sha256(b).hexdigest()
SELECTION=[
 ('model1-redist1-calendar-depths3','partial-individual'),
 ('model2-redist2-calendar-depths5','partial-zero-final-maximum'),
 ('model3-redist2-calendar-depths3','partial-zero-final-maximum'),
 ('model3-redist2-calendar-depths5-future','partial-zero-final-maximum')]

def main():
 p=argparse.ArgumentParser()
 for name in ('inputs','reference-work','build','output'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--optimization',choices=('O0','O2'),required=True);p.add_argument('--expected-head',required=True);p.add_argument('--qualified-reuse',type=Path);a=p.parse_args()
 git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=git('rev-parse','HEAD').decode().strip();assert head==a.expected_head
 assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 assert a.build.is_dir() and not list(a.build.iterdir());a.output.mkdir()
 source=(a.inputs/'SOURCE.json').read_bytes();fixture=json.loads(source);lookup={v['case']:v for v in fixture['rows']}
 reuse=json.loads(a.qualified_reuse.read_bytes()) if a.qualified_reuse else {}
 allowed={seed+'-'+variant for seed,new_variant in SELECTION for variant in ('legacy-depths',new_variant)}
 assert set(reuse)<=allowed
 q=dict(status='RUNNING_FOCUSED_ORIGINAL_DEPTH49_CURRENT_SEAMS_NOT_ADMITTED',actual_source=head,controller_sha256=H(Path(__file__).read_bytes()),input_SOURCE_sha256=H(source),optimization=a.optimization,selection=SELECTION,commands=[],contexts=[],pairs=[],old_qualified_full_periods_reexecuted=0,new_full35day_periods_selected=0,days_per_prefix=3,expected_build_peak_bytes_less_than=1073741824,actual_free_before=shutil.disk_usage(a.build).free,canonical_admission=False)
 save=lambda:(a.output/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n')
 def run(cmd,label):
  record=dict(command=list(map(str,cmd)),label=label,actual_source=head);started=time.perf_counter()
  try:
   with (a.output/(label+'.stdout')).open('xb') as stdout,(a.output/(label+'.stderr')).open('xb') as stderr:
    child=subprocess.run(record['command'],cwd=R,stdout=stdout,stderr=stderr,timeout=300)
   record['returncode']=child.returncode
  except subprocess.TimeoutExpired:record['censored_seconds']=300;raise
  finally:record['seconds']=time.perf_counter()-started;q['commands'].append(record);save()
  child.check_returncode()
 save()
 try:
  for seed,variant in SELECTION:
   pair=[]
   for selected in ('legacy-depths',variant):
    case=seed+'-'+selected;row=lookup[case];inputs=a.inputs/case
    for n,h in row['inventory'].items():assert H((inputs/n).read_bytes())==h
    short='c'+format(len(q['contexts'])+1,'02d');bundle=a.build/short/'bundle';profile=a.output/(short+'w')
    record=dict(case=case,selected_fixture=row,status='RUNNING_NOT_QUALIFIED',actual_short_label=short);q['contexts'].append(record);save()
    if case in reuse:
     prior=reuse[case];bundle=Path(prior['bundle']);profile=Path(prior['profile'])
     original=(profile/'RESULT.json').read_bytes();previous=json.loads(original)
     assert H(original)==prior['RESULT_sha256'] and H((bundle/'BUILD.json').read_bytes())==prior['BUILD_sha256']
     assert previous['actual_binary_producer_source']==prior['actual_producer'] and previous['days']==3 and previous['optimization']==a.optimization
     assert previous['status']=='ACTUAL_GENERAL_CALENDAR_TILLAGE_HOST_PHYSICAL_NATIVE_EXACT_COLD_AND_ORIGINAL_OUTPUT_PASS_NOT_ADMITTED'
     assert dict(previous['input_inventory'])==row['inventory']
     assert not git('diff','--name-only',prior['actual_producer'],head,'--','app','src','tools','reference')
     record['original_completed_profile_reused']=dict(**prior,model_executions=0,compiler_executions=0,complete_program_dependency_bridge_unchanged=True,original_metadata_rebound=False)
    else:
     run([sys.executable,'-B',R/'tools/solute/run_water.py','--model','HYBRID_NOMACRO_WATER','--experimental-project',inputs,'--original-output','--experimental-tillage-reference','tillage-saturated-redistribution-reference48-v1','--experimental-time-step-policy','configured-dtmax-physical-growth-v2','--experimental-water-polish-policy','strict-water-always-polish-v1','--reference-work',a.reference_work,'--build-only','--donor-opt',a.optimization,'--kernel-opt',a.optimization,'--output',bundle],case+'-build')
     run([sys.executable,'-B',R/'tests/nomacro_drainage/active_tillage49_runtime.py','--input',inputs,'--reference-work',a.reference_work,'--bundle',bundle,'--binary-producer',head,'--optimization',a.optimization,'--output',profile],case+'-prefix')
    record.update(actual_profile=str(profile),actual_bundle=str(bundle));save()
    science=observe(profile,bundle,inputs);(a.output/(short+'-INDEPENDENT.json')).write_text(json.dumps(science,indent=2)+'\n')
    guards=compiled(inputs,bundle,a.reference_work,profile,a.output/(short+'n'),1,'strict-water-always-polish-v1')
    roles={v['role']:v for v in guards['controls']}
    assert not roles['immutable-same-horizon-individual-depth']['ready'] and not roles['immutable-same-compartment-maximum-and-table']['ready']
    public=transactions(inputs,bundle,a.reference_work,profile,a.output/(short+'p'),1)
    refusals=early(inputs,bundle,a.reference_work,Path(public['actual_current_reader_checkpoint']),a.output/(short+'e'),False,2)
    record.update(status='FOCUSED_ORIGINAL_DEPTH49_CURRENT_PHYSICAL_NATIVE_PUBLIC_AND_EARLY_SEAMS_PASS_NOT_ADMITTED',actual_BUILD_sha256=H((bundle/'BUILD.json').read_bytes()),actual_profile_RESULT_sha256=H((profile/'RESULT.json').read_bytes()),science=science,compiled=guards,public=public,early=refusals)
    save();pair.append(profile);print('FOCUSED_ORIGINAL_DEPTH49_CONTEXT_PASS',a.optimization,case,flush=True)
   rows=lambda path:[json.loads(v) for v in (path/'trajectory/daily.jsonl').read_bytes().splitlines()]
   old,new=map(rows,pair)
   physical=lambda rows:[{k:v for k,v in r.items() if k not in ('column','revision','active_tillage_state')} for r in rows]
   assert physical(old)==physical(new),'Changed actual physical prefix despite identical original effective horizons'
   q['pairs'].append(dict(seed=seed,variant=variant,actual_current_producer=head,days=3,all_physical_fields_except_literal_input_bound_native_receipt_exact=True,literal_input_bound_native_receipts_kept_distinct=True,legacy_profile=str(pair[0]),new_depth_profile=str(pair[1])));save()
  assert len(q['contexts'])==8 and len(q['pairs'])==4
  q.update(status='FOCUSED_ORIGINAL_DEPTH49_FOUR_PAIRED_PREFIXES_8_CURRENT_NATIVE_PUBLIC_AND_EARLY_CONTEXTS_PASS_NOT_ADMITTED',actual_primary_days=24,actual_own_cold_windows=8,compiled_native_refusals=sum(not v['ready'] for c in q['contexts'] for v in c['compiled']['controls']),compiled_genuine_controls=sum(v['ready'] for c in q['contexts'] for v in c['compiled']['controls']),public_interface_endpoints=sum(c['public']['public_endpoints'] for c in q['contexts']),early_whole_public_refusals=sum(len(c['early']['controls']) for c in q['contexts']))
 except Exception as error:q.update(status='FAILED_FOCUSED_ORIGINAL_DEPTH49_CONTEXT_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:q['actual_free_after']=shutil.disk_usage(a.build).free;save()
 assert git('rev-parse','HEAD').decode().strip()==head and not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 print(q['status'],a.optimization,flush=True)

if __name__=='__main__':main()
