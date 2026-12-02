"""Independent actual host science through literal archived producer/path mappings."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,json
from analytical_hydraulic_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from active_tillage43_host_science import observe
R=Path(__file__).resolve().parents[2]
DATA='149048c8581b1dac875e421a31e610836a44b73b'
SHA=lambda b:hashlib.sha256(b).hexdigest()

def host_cohorts(proof=None):
 proof=proof or GitArchiveSource(R,DATA);records=[]
 with ExitStack() as stack:
  for platform,opt in [('Windows','O0'),('Windows','O2'),('Ubuntu','O0'),('Ubuntu','O2')]:
   stem=('TILLAGE43_WINDOWS_'+opt+'_HOST_COHORT_RAW_V1' if platform=='Windows' else 'TILLAGE43_UBUNTU_'+opt+('_RECOVERY_ORIGINAL_V1' if opt=='O0' else '_FIRST_ORIGINAL_V1'))
   store=Archive(proof,stem,stack)
   if platform=='Windows':
    roots=store.record['origins'];normal=lambda s:str(s).replace('\\','/').rstrip('/')
    roots=sorted([(normal(k),v) for k,v in roots.items()],key=lambda v:len(v[0]),reverse=True)
    def resolve(path):
     value=normal(path)
     for source,target in roots:
      if value==source or value.startswith(source+'/'):return store.view(target+value[len(source):])
     raise ValueError('Unmapped literal original Windows producer path: '+value)
    batch=json.loads(store.get('evidence/tillage43-host-cohort-'+opt+'-v1/BATCH.json'));inputs=store.view('work/tillage43-host-inputs-v1')
   else:
    prefix='/home/runner/work/_temp/tillage43/'
    def resolve(path):
     assert str(path).startswith(prefix);return store.view(str(path).removeprefix(prefix))
    batch=json.loads(store.get('observations/BATCH.json'));inputs=store.view('inputs')
   assert batch['status']=='ELEVEN_ACTUAL_TILLAGE_HOST_FULL35_COLD_NATIVE_AND_OUTPUT_CONTEXTS_PASS_NOT_ADMITTED'
   assert len(batch['contexts'])==11 and not batch['failures'] and batch['optimization']==opt
   cases=[]
   for item in batch['contexts']:
    profile,bundle=resolve(item['runtime']),resolve(item['bundle'])
    assert SHA((profile/'RESULT.json').read_bytes())==item['original_RESULT_sha256']
    assert SHA((bundle/'BUILD.json').read_bytes())==item['actual_BUILD_sha256']
    science=observe(profile,bundle,inputs/item['case'],resolve)
    assert science['actual_binary_producer']==item['actual_binary_producer']
    cases.append(science)
   assert sum(v['days'] for v in cases)==385 and sum(len(v['cold']) for v in cases)==34
   records.append(dict(platform=platform,optimization=opt,archive_sha256=store.record['sha256'],contexts=cases,model_executions=0))
 return dict(status='FOUR_GENUINE_ACTUAL_HOST_COHORTS_INDEPENDENT_SCIENCE_PASS',actual_data_commit=DATA,cohorts=records,contexts=44,primary_days=1540,exact_cold_windows=136,original_source_BUILD_or_path_fields_rewritten=False,qualified_periods_reexecuted=0)

if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=host_cohorts();a.output.write_text(json.dumps(q,indent=2)+'\n');print(q['status'],q['contexts'],q['primary_days'])
