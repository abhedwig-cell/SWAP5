"""Independent actual host science through literal archived producer/path mappings."""
from contextlib import ExitStack
from pathlib import Path
import hashlib,json,subprocess
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from active_tillage47_host_science import observe
R=Path(__file__).resolve().parents[2]
DATA='036c8771c010c20b07d623055892ba182dc2b5ed'
SHA=lambda b:hashlib.sha256(b).hexdigest()

def host_cohorts(proof=None):
 proof=proof or GitArchiveSource(R,DATA);records=[];source_cache={}
 def source_identity(digest,path,producer):
  key=(producer,path)
  if key not in source_cache:source_cache[key]=subprocess.check_output(['git','show',producer+':'+path],cwd=R)
  body=source_cache[key]
  assert digest in (SHA(body),SHA(body.replace(b'\n',b'\r\n'))),(producer,path)

 with ExitStack() as stack:
  for platform,opt in [('Windows','O0'),('Windows','O2'),('Ubuntu','O0'),('Ubuntu','O2')]:
   stem=('TILLAGE47_WINDOWS_'+opt+'_HOST_COHORT_RAW_V1' if platform=='Windows' else 'TILLAGE47_UBUNTU_'+opt+'_ORIGINAL_ARTIFACT_V1')
   store=Archive(proof,stem,stack)
   if platform=='Windows':
    roots=store.record['origins'];normal=lambda s:str(s).replace('\\','/').rstrip('/')
    roots=sorted([(normal(k),v) for k,v in roots.items()],key=lambda v:len(v[0]),reverse=True)
    def resolve(path):
     value=normal(path)
     for source,target in roots:
      if value==source or value.startswith(source+'/'):return store.view(target+value[len(source):])
     raise ValueError('Unmapped literal original Windows producer path: '+value)
    batch=json.loads(store.get('evidence/tillage47-host-cohort-'+opt+'-v1/BATCH.json'));inputs=store.view('work/tillage47-inputs-v1')
   else:
    prefix='/home/runner/work/_temp/tillage47/'
    def resolve(path):
     assert str(path).startswith(prefix);return store.view(str(path).removeprefix(prefix))
    batch=json.loads(store.get('observations/BATCH.json'));inputs=store.view('inputs')
   assert batch['status']=='TWENTY_ONE_ACTUAL_GENERAL_CALENDAR_TILLAGE_HOST_FULL35_COLD_NATIVE_AND_OUTPUT_CONTEXTS_PASS_NOT_ADMITTED'
   assert len(batch['contexts'])==21 and not batch['failures'] and batch['optimization']==opt
   cases=[]
   for item in batch['contexts']:
    profile,bundle=resolve(item['runtime']),resolve(item['bundle'])
    assert SHA((profile/'RESULT.json').read_bytes())==item['original_RESULT_sha256']
    assert SHA((bundle/'BUILD.json').read_bytes())==item['actual_BUILD_sha256']
    runtime=json.loads((profile/'RESULT.json').read_bytes());producer=runtime['actual_binary_producer_source'];meta=json.loads((bundle/'BUILD.json').read_bytes());identity=meta['identity']
    for key,name in [('host','daily_host.py'),('driver','main.f90'),('adapter','donor_adapter.f90')]:source_identity(identity[key],'app/hybrid_water/'+name,producer)
    source_identity(identity['active_tillage43']['source_sha256'],'app/hybrid_water/active_tillage43.py',producer)
    for name,digest in identity['kernel_sources']:source_identity(digest,name,producer)
    assert identity['compiler_sha256']==('d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371' if platform=='Windows' else '3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e')
    for key in ('donor_flags','kernel_flags'):
     assert all(flag in identity[key] for flag in ['-'+opt,'-ffp-contract=off','-march=x86-64','-mtune=generic'])
    for role,digest in meta['executable_sha256'].items():assert SHA((bundle/('day_'+role+('.exe' if platform=='Windows' else ''))).read_bytes())==digest
    science=observe(profile,bundle,inputs/item['case'],resolve)
    assert science['actual_binary_producer']==item['actual_binary_producer']
    cases.append(science)
   assert sum(v['days'] for v in cases)==735 and sum(len(v['cold']) for v in cases)==171
   records.append(dict(platform=platform,optimization=opt,archive_sha256=store.record['sha256'],contexts=cases,model_executions=0))
 return dict(status='FOUR_GENUINE_ACTUAL_HOST_COHORTS_INDEPENDENT_SCIENCE_PASS',actual_data_commit=proof.revision,retained_host_archive_data_commit=DATA,cohorts=records,contexts=84,primary_days=2940,exact_cold_windows=684,original_source_BUILD_or_path_fields_rewritten=False,qualified_periods_reexecuted=0)

if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=host_cohorts();a.output.write_text(json.dumps(q,indent=2)+'\n');print(q['status'],q['contexts'],q['primary_days'])
