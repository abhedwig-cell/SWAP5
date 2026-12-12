"""Independent literal Windows wider/interior/short observations; no model runs."""
from contextlib import ExitStack
from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'tests/nomacro_drainage'))
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from tillage_weather54_archive_science import audit_context,H
W='C:/Users/Veldh012/SWAP5-work/01a1e8b4-228b-75f1-8ac4-b07ca1e15713-a9ded600'
OLD='6aaaca5121a4d6208abdf0f0e554665d22615459'
NEW='bc062f45a3ffa8b6e8de66e8348fea46b13e4c23'
FIRST='TILLAGE54_FIRST_WIDER34_CURRENT_CAMPAIGNS_PASSES_PREBUILD_POLICY_REFUSALS_AND_ORIGINAL_CALCGWL_FAILURES_RAW_V14'
RETRY='TILLAGE54_REPAIRED_WIDER_RETRY24_PASSES_AND_EIGHT_ORIGINAL_CALCGWL_FAILURES_RAW_V18'
NAMED='TILLAGE54_FOUR_INTERIOR_CURRENT_CONTEXTS_AND_ORIGINAL_OPTIONAL_WEATHER_DEFAULTS_RAW_V12'
INLINE='TILLAGE54_FOUR_CURRENT_INLINE_INTERIOR_NATIVE_PUBLIC_CONTEXTS_AND_ORIGINAL_WITNESSES_RAW_V17'
OPTIONAL='TILLAGE54_FOUR_CURRENT_OPTIONAL_WEATHER_DEFAULT_SHORT_NATIVE_PUBLIC_CONTEXTS_RAW_V15'
NAMED_INPUTS='TILLAGE54_INTERIOR_RETAINED49_DEPTH3_INPUTS_AND_EXACT_FACTORY_CODE_RAW_V9'
OPTIONAL_INPUTS='TILLAGE54_EFFECTIVE_WEATHER_NINE_REACHABILITY_INPUTS_FACTORY_AND_PROBE_CODE_RAW_V11'

def audit(data,progress=None):
 proof=GitArchiveSource(R,data);records=[];negatives=[];members=0;prior_hashes={}
 specs=[(FIRST,'t54w','-v1',OLD,14,35,None),(RETRY,'t54wr','-v2',NEW,12,35,None),(NAMED,'t54i','-v1',OLD,2,35,NAMED_INPUTS),(INLINE,'t54il','-v1',NEW,2,35,None),(OPTIONAL,'t54df','-v1',NEW,2,3,OPTIONAL_INPUTS)]
 for stem,prefix,suffix,producer,expected,days,input_stem in specs:
  with ExitStack() as stack:
   archive=Archive(proof,stem,stack);sources=[archive]
   if input_stem:sources.append(Archive(proof,input_stem,stack))
   def resolve(path):
    value=str(path).replace('\\','/');assert value.startswith(W+'/'),value
    name=value[len(W)+1:];name=name if name.startswith('evidence/') else 'work/'+name
    matched=[a for a in sources if name in a.names or any(k.startswith(name+'/') for k in a.names)]
    assert matched,'Missing literal archived path '+name
    return matched[0].view(name)
   for opt in ['0','2']:
    base=W+'/evidence/'+prefix+opt+suffix
    raw=archive.get('evidence/'+prefix+opt+suffix+'/RESULT.json');cohort=json.loads(raw)
    assert cohort['actual_source']==producer and cohort['optimization']=='O'+opt and cohort['passed_contexts']==expected
    assert cohort['old_qualified_full_periods_reexecuted']==cohort['excluded_tillage9_model_periods']==0
    commands={v['role']:v for v in cohort['commands']}
    if stem==FIRST:prior_hashes[opt]=H(raw)
    if stem==RETRY:
     prior=cohort['prior_actual_cohort_custody']
     assert prior['actual_source']==OLD and prior['actual_result_sha256']==prior_hashes[opt]
     assert len(prior['inherited_actual_passed_contexts'])==14 and len(prior['retained_actual_physical_failures'])==4
     assert all(not c['original_identities_rebound'] and not c['full_period_reexecuted'] for c in prior['inherited_actual_passed_contexts'])
    passed=prebuild=domain=0
    for c in cohort['contexts']:
     case=c['case']
     if c['status']=='FAILED_WIDER54_CONTEXT_NOT_QUALIFIED':
      build=commands[case+'-build'];assert build['returncode']!=0 or commands[case+'-period']['returncode']==1
      if build['returncode']!=0:
       assert stem==FIRST;prebuild+=1;role='PREBUILD_WRONG_POLICY_REFUSAL'
      else:
       profile=resolve(c['actual_profile']);rows=(profile/'trajectory/daily.jsonl').read_bytes().splitlines()
       assert len(rows)==4 and b'The groundwater level descends below the lower boundary' in (profile/'trajectory/original/swap.err').read_bytes()
       assert ('bottom4' in case if stem==FIRST else 'bottom3' in case)
       domain+=1;role='ORIGINAL_CALCGWL_DOMAIN_FAILURE_AFTER_FOUR_ACCEPTED_DAYS'
      negatives.append(dict(case=case,optimization='O'+opt,actual_binary_producer=producer,role=role,positive_qualification=False))
      continue
     current=dict(c)
     if days==3:
      current['mode']='constant' if c['temperature']['constant'] else 'analytical'
      assert isinstance(c['compiled'],dict) and c['compiled']['day']==1
      current['compiled']=[c['compiled']]
      assert c['status']=='OPTIONAL_WEATHER_DEFAULT_THREE_DAY_NATIVE_PUBLIC_FOCUSED_PASS_NOT_FULL_PERIOD_QUALIFICATION'
     else:assert c['status'] in ['WIDER54_CONTEXT_PHYSICAL_ROOT_NATIVE_PUBLIC_FOCUSED_PASS_NOT_ADMITTED','INTERIOR54_CONTEXT_PHYSICAL_ROOT_NATIVE_PUBLIC_FOCUSED_PASS_NOT_ADMITTED']
     result=audit_context(current,resolve,base+'/'+case+'-public',[base+'/'+case+'-early-public',base+'/'+case+'-early-adopt'],producer,producer,'O'+opt,'Windows',expected_days=days,origin_day=1 if days==3 else 14)
     records.append(dict(case=case,expected_days=days,**result));passed+=1
     if progress:
      progress.write_bytes(json.dumps(dict(status='RUNNING_ARCHIVE_OBSERVER_NOT_TERMINAL_QUALIFICATION',data=data,contexts=records,negative_roles=negatives,actual_observer_method_sha256=H(Path(__file__).read_bytes())),indent=2).encode()+b'\n')
     print('ARCHIVED_CONTEXT_CHECKED',stem,opt,case,flush=True)
    assert passed==expected
    assert (prebuild,domain)==((16,4) if stem==FIRST else (0,4) if stem==RETRY else (0,0))
   for a in sources:
    for name in a.names:a.get(name)
    members+=len(a.names)
 full=[c for c in records if c['expected_days']==35];short=[c for c in records if c['expected_days']==3]
 assert len(full)==60 and len(short)==4
 assert sum(c['root']['primary_days'] for c in full)==2100 and sum(c['root']['primary_days'] for c in short)==12
 assert len(negatives)==48
 return dict(status='SIXTY_WIDER_INTERIOR_FULL_AND_FOUR_SHORT_WINDOWS_ARCHIVED_PHYSICAL_ROOT_NATIVE_PUBLIC_PASS_NEGATIVE_ROLES_PRESERVED_NOT_ADMITTED',data=data,contexts=records,negative_roles=negatives,actual_archive_members_read=members,full_primary_days=2100,short_primary_days=12,compiler_executions=0,model_executions=0,unchanged_qualified_full_periods_reexecuted=0,excluded_tillage9_model_periods=0,canonical_admission=False)

if __name__=='__main__':
 q=audit(sys.argv[1],Path(sys.argv[2]+'.progress.json'));Path(sys.argv[2]).write_bytes(json.dumps(q,indent=2).encode()+b'\n')
 print(q['status'],len(q['contexts']),q['actual_archive_members_read'],flush=True)
