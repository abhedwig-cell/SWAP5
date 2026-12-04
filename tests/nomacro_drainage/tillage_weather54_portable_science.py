"""Read official54 artifacts without rerunning any physical period."""
from pathlib import Path
from contextlib import ExitStack
import hashlib,io,json,subprocess,sys,zipfile
R=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'tests/nomacro_drainage'))
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from tillage_weather54_source_snapshot import SCOPES
from tillage_weather54_archive_science import audit_context
SOURCE='a0b53b256bc12b2fda2842eed0854bc9375fd4b7'
ROOT='/home/runner/work/_temp/tillage54/'
H=lambda raw:hashlib.sha256(raw).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)

def indexed_source(store):
 record=json.loads(store.get('source/actual-producer-source-inventory.json'));raw=store.get('source/actual-producer-source.zip')
 assert record['actual_source']==SOURCE and record['actual_tree']==git('rev-parse',SOURCE+'^{tree}').decode().strip()
 assert (record['bytes'],record['sha256'])==(len(raw),H(raw)) and record['network_or_git_archive_executions']==0
 expected={}
 for entry in git('ls-tree','-r','-z',SOURCE,'--',*SCOPES).split(b'\0'):
  if entry:
   header,name=entry.split(b'\t',1);mode,kind,oid=header.decode().split();assert kind=='blob';expected[name.decode()]=(mode,oid)
 assert set(expected)==set(record['files'])
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==len(expected) and set(z.namelist())==set(expected)
  for name,(mode,oid) in expected.items():
   data=z.read(name);item=record['files'][name]
   assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==oid
   assert (item['mode'],item['indexed_git_blob'],item['bytes'],item['sha256'])==(mode,oid,len(data),H(data))
 return dict(actual_source=SOURCE,indexed_blobs=len(expected),exact_original_Git_blob_IDs_verified=True,network_or_git_archive_executions=0)

def audit(data,optimizations=('O0','O2'),progress=None):
 assert tuple(optimizations) in [('O0',),('O2',),('O0','O2')]
 proof=GitArchiveSource(R,data);records=[];negatives=[];captures=[];members=0
 for opt in optimizations:
  with ExitStack() as stack:
   store=Archive(proof,'TILLAGE54_UBUNTU_'+opt+'_ORIGINAL_ARTIFACT_V1',stack)
   assert store.record['actual_workflow_source']==SOURCE and store.record['original_run_id']==47227177999
   assert not store.record['censored_job'] and store.record['original_HTTP_archive_bytes_claimed']
   assert store.get('actual-source.txt').decode().strip()==SOURCE
   assert store.get('actual-tree.txt').decode().strip()==git('rev-parse',SOURCE+'^{tree}').decode().strip()
   captures.append(indexed_source(store));portable=json.loads(store.get('PORTABLE.json'))
   assert portable['status']=='ACTUAL_LINUX33_VALID_FULL_TWO_SHORT_CONTEXTS_EIGHT_ORIGINAL_DOMAIN_FAILURES_NOT_GLOBAL_MIGRATION_OR_EQUIVALENCE'
   assert portable['actual_producer']==SOURCE and portable['optimization']==opt
   assert len(portable['commands'])==5 and portable['source_only_provider_model_executions']==0
   assert {v['role']:v['returncode'] for v in portable['commands']}==dict(pulsed=0,wider=1,named=0,inline=0,optional=0)
   prepared=store.get('original-provider/PREPARED.json');assert H(prepared)==portable['actual_PREPARED_sha256']
   for name,digest in json.loads(prepared)['provider_files'].items():assert H(store.get('original-provider/'+name))==digest
   workflow='.github/workflows/nomacro-tillage-weather54.yml'
   assert store.get('actual-workflow-path.txt').decode().strip()==workflow and store.get('actual-workflow.yml')==git('show',SOURCE+':'+workflow)
   def resolve(path):
    value=str(path).replace('\\','/').rstrip('/');assert value.startswith(ROOT),value
    return store.view(value[len(ROOT):])
   for family,positive,days in [('pulsed',3,35),('wider',26,35),('named',2,35),('inline',2,35),('optional',2,3)]:
    batch=json.loads(store.get(family+'-observations/RESULT.json'))
    assert batch==portable['families'][family] and batch['actual_source']==SOURCE and batch['optimization']==opt
    assert batch['old_qualified_full_periods_reexecuted']==batch.get('excluded_tillage9_model_periods',0)==0
    terminal=('SELECTED_WEATHER_BOUNDARY54_TEMPERATURE_COHORT_LAWS_NONZERO_ROOT_NATIVE_PUBLIC_PASS_NOT_ADMITTED' if family=='pulsed' else 'WIDER34_SELECTED_COHORT_TERMINAL_WITH_UNQUALIFIED_CONTEXTS' if family=='wider' else 'INTERIOR54_SELECTED_COHORT_FOCUSED_PASS_NOT_ADMITTED')
    assert batch['status']==terminal
    commands={v['role']:v for v in batch['commands']};passed=failed=0
    for c in batch['contexts']:
     case=c['mode'] if family=='pulsed' else c['case']
     if c.get('status')=='FAILED_WIDER54_CONTEXT_NOT_QUALIFIED':
      assert family=='wider' and commands[case+'-build']['returncode']==0 and commands[case+'-period']['returncode']==1
      profile=resolve(c['actual_profile']);assert len((profile/'trajectory/daily.jsonl').read_bytes().splitlines())==4
      assert b'The groundwater level descends below the lower boundary' in (profile/'trajectory/original/swap.err').read_bytes()
      assert 'bottom3' in case or 'bottom4' in case
      negatives.append(dict(case=case,optimization=opt,actual_binary_producer=SOURCE,accepted_days=4,role='ORIGINAL_CALCGWL_DOMAIN_FAILURE_NOT_POSITIVE_QUALIFICATION'));failed+=1;continue
     base=ROOT+family+'-observations/'+case;current=dict(c)
     records.append(dict(family=family,case=case,expected_days=days,**audit_context(current,resolve,base+'-public',[base+'-early-public',base+'-early-adopt'],SOURCE,SOURCE,opt,'Ubuntu',expected_days=days,origin_day=1 if days==3 else 14)))
     passed+=1
     if progress:progress.write_bytes(json.dumps(dict(status='RUNNING_ARCHIVED_UBUNTU_OBSERVER_NOT_TERMINAL_QUALIFICATION',data=data,selected_optimizations=list(optimizations),contexts=records,negative_roles=negatives,actual_observer_method_sha256=H(Path(__file__).read_bytes())),indent=2).encode()+b'\n')
     print('ARCHIVED_UBUNTU_CONTEXT_CHECKED',opt,family,case,flush=True)
    assert passed==positive and failed==(8 if family=='wider' else 0)
   for name in store.names:store.get(name)
   members+=len(store.names)
 full=[c for c in records if c['expected_days']==35];short=[c for c in records if c['expected_days']==3]
 assert len(full)==33*len(optimizations) and len(short)==2*len(optimizations) and len(negatives)==8*len(optimizations)
 return dict(status=('SIXTY_SIX_FULL_FOUR_SHORT_UBUNTU54_ARCHIVED_PHYSICAL_ROOT_NATIVE_PUBLIC_CONTEXTS_AND_SIXTEEN_DOMAIN_FAILURES_INDEPENDENT_PASS_NOT_ADMITTED' if len(optimizations)==2 else 'ONE_OPTIMIZATION_33_FULL_TWO_SHORT_UBUNTU54_INDEPENDENT_ARCHIVED_PASS_EIGHT_DOMAIN_FAILURES_PRESERVED_NOT_ADMITTED'),selected_optimizations=list(optimizations),data=data,contexts=records,negative_roles=negatives,actual_source_captures=captures,actual_archive_members_read=members,full_primary_days=sum(v['root']['primary_days'] for v in full),short_primary_days=sum(v['root']['primary_days'] for v in short),compiler_executions=0,model_executions=0,unchanged_qualified_full_periods_reexecuted=0,excluded_tillage9_model_periods=0,canonical_admission=False)

if __name__=='__main__':
 q=audit(sys.argv[1],tuple(sys.argv[3].split(',')) if len(sys.argv)>3 else ('O0','O2'),Path(sys.argv[2]+'.progress.json'));Path(sys.argv[2]).write_bytes(json.dumps(q,indent=2).encode()+b'\n');print(q['status'],len(q['contexts']))
