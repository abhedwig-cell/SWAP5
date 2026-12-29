"""Independent six-context Windows science from real immutable Git archive bytes.

No model process, compilation, producer projection or prior source guard runs.
"""
from contextlib import ExitStack
from pathlib import Path
import json
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from tillage_weather54_archive_science import audit_context

R=Path(__file__).resolve().parents[2]
DATA='4976440bf6431927ce028b632fdb44e0a360ea1e'
W='C:/Users/Veldh012/SWAP5-work/01a1e8b4-228b-75f1-8ac4-b07ca1e15713-a9ded600'
CONSTANT='TILLAGE54_WINDOWS_CONSTANT_PULSED_ROOT_NATIVE_PUBLIC_RAW_V3'
THERMAL='TILLAGE54_WINDOWS_ANALYTICAL_NUMERICAL_PULSED_ROOT_NATIVE_PUBLIC_RAW_V4'
EXPECTED={CONSTANT:'b91c0857a6835fbde7083f73214104a581c5586096250349d378056207717e33',
          THERMAL:'504427b6bacaa08a3ea46b52d220677a2f456716a19e2836e223929df4363530'}


def audit(proof=None):
 proof=proof or GitArchiveSource(R,DATA);records=[];members=0
 with ExitStack() as stack:
  for stem in [CONSTANT,THERMAL]:
   archive=Archive(proof,stem,stack);assert archive.record['sha256']==EXPECTED[stem]
   def resolve(path):
    value=str(path).replace('\\','/');prefix=W+'/'
    assert value.startswith(prefix),value
    name=value[len(prefix):]
    return archive.view(name if name.startswith('evidence/') else 'work/'+name)
   if stem==CONSTANT:
    science=json.loads(archive.get('evidence/TILLAGE54_INITIAL_WINDOWS_INDEPENDENT_LAWS_ROOT_AND_SCOPE_V1.json'))
    scope=science['input_only_user_scope']
    assert len(scope['refused'])==2 and len(scope['ordinary_paired9_preserved'])==6
    assert len(scope['positive_tillage_renderers'])==2 and scope['process_attempts']==[]
    assert scope['compiler_executions']==scope['model_executions']==scope['excluded_combination_model_periods']==0
   for optimization in ['0','2']:
    if stem==CONSTANT:
     producer='5aa9062e2ac96a0ed1a08277650152aca3012bd9'
     public_source='bf161a6407a201e9a9676503a1e08d939b10fe6f'
     controls=json.loads(archive.get('evidence/t54c'+optimization+'-v1/RESULT.json'))
     prior=next(v for v in science['contexts'] if v['optimization']=='O'+optimization)
     contexts=[dict(actual_profile=W+'/evidence/t54p'+optimization+'-v1',
                    actual_bundle=W+'/t54b'+optimization+'v1/b',mode='constant',
                    tillage=prior['tillage'],root=prior['root'],temperature=prior['temperature'],
                    compiled=controls['compiled'],public=controls['public'],early=controls['early'])]
    else:
     producer=public_source='fd4789969f5e488889f690e6271241eb0e677553'
     cohort=json.loads(archive.get('evidence/t54x'+optimization+'-v1/RESULT.json'))
     assert cohort['actual_source']==producer
     assert cohort['status']=='SELECTED_WEATHER_BOUNDARY54_TEMPERATURE_COHORT_LAWS_NONZERO_ROOT_NATIVE_PUBLIC_PASS_NOT_ADMITTED'
     contexts=cohort['contexts'];assert [c['mode'] for c in contexts]==['analytical','numerical']
    for c in contexts:
     base=W+'/evidence/'+('t54c'+optimization+'-v1' if stem==CONSTANT else 't54x'+optimization+'-v1')
     mode='' if stem==CONSTANT else c['mode']+'-'
     public=base+'/'+mode+'public'
     early=[base+'/'+mode+'early-public',base+'/'+mode+'early-adopt']
     records.append(audit_context(c,resolve,public,early,producer,public_source,'O'+optimization,'Windows'))
   for name in archive.names:archive.get(name)
   members+=len(archive.names)
 assert len(records)==6 and members==12235
 counts=dict(primary_days=sum(v['root']['primary_days'] for v in records),
             cold_windows=sum(v['root']['own_cold_windows'] for v in records),
             compiled_refusals=sum(v['compiled_refusals'] for v in records),
             genuine_compiled=sum(v['genuine_compiled'] for v in records),
             public_endpoints=sum(v['public_endpoints'] for v in records),
             early_refusals=sum(v['early_refusals'] for v in records))
 assert list(counts.values())==[210,48,324,24,24,180]
 return dict(status='SIX_WINDOWS_PULSED54_INDEPENDENT_ARCHIVED_PHYSICAL_ROOT_NATIVE_PUBLIC_PASS_NOT_ADMITTED',
             data=proof.revision,contexts=records,actual_Git_archive_members_read=members,
             counts=counts,model_executions=0,compiler_executions=0,excluded_tillage9_model_periods=0,
             unchanged_qualified_full_periods_reexecuted=0,canonical_admission=False)
