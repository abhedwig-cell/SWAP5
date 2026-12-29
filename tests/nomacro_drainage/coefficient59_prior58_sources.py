"""Re-emit six genuine58 interfaces on59; compare complete accepted sources/objects."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
DATA='2b14292a97e24437597cc75fbbdff51f11c0bccc';STEM='COEFFICIENT58_WINDOWS_O2_ORIGINAL_TIMEOUT_AND_MINIMAL_RECOVERY_RAW_V6'
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for name in ['reference','inputs','output','report']:p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();g=lambda *v:subprocess.check_output(['git',*v],cwd=R);head=g('rev-parse','HEAD').decode().strip()
 assert not g('status','--porcelain=v1','--untracked-files=all','--ignored') and a.output.is_dir() and not list(a.output.iterdir()) and not a.report.exists()
 from experimental_project import load
 from coefficient58_policies import policies
 import daily_host
 rows=json.loads((a.inputs/'SOURCE.json').read_bytes())['rows'];assert len(rows)==6
 q=dict(status='RUNNING_CURRENT59_PRIOR58_SOURCE_OBJECT_PRESERVATION',actual_candidate=head,actual_old_data=DATA,actual_old_archive=STEM,optimization='O2',contexts=[],blocked_calls=[],compiler_executions=0,model_executions=0,old_BUILD_or_SOURCE_rebound=False,old_frozen_owner_executed=False,canonical_admission=False)
 save=lambda:a.report.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8')
 original=subprocess.Popen
 def guarded(cmd,*args,**kwargs):
  if not isinstance(cmd,(list,tuple)) or Path(str(cmd[0])).stem.lower()!='git':q['blocked_calls'].append(str(cmd));raise AssertionError('Compiler/model forbidden in source preservation')
  return original(cmd,*args,**kwargs)
 subprocess.Popen=guarded
 try:
  with ExitStack() as stack:
   archive=Archive(GitArchiveSource(R,DATA),STEM,stack)
   for i,row in enumerate(rows):
    item=dict(name=row['name']);q['contexts'].append(item);target=a.output/('c'+str(i));target.mkdir();save()
    try:
     inputs=a.inputs/row['name'];assert all(H((inputs/n).read_bytes())==v for n,v in row['inventory'].items())
     prefix='work/c58q2v1/c'+str(i)+'/bundle/';raw=archive.get(prefix+'BUILD.json');old=json.loads(raw);identity=old['identity']
     soil,water=policies(inputs);project=load(inputs,original_output=True,soil_table_policy=soil,water_polish_policy=water)
     assert old['inputs']==dict(project.input_inventory) and identity['soil_table_policy']==soil and identity['water_polish_policy']==water
     emission=daily_host.build(a.reference,target,budget_retry=True,runtime_checkpoint=True,kernel_opt='O2',donor_opt='O2',project=project,source_only=True)
     assert emission['compiler_executions']==emission['model_executions']==0 and emission['actual_head']==head
     differences=[]
     assert set(emission['generated'])==set(identity['donor_generated'])
     for name,digest in emission['generated'].items():
      body=archive.get(prefix+name);assert H(body)==identity['donor_generated'][name]
      if H((target/name).read_bytes())!=H(body):differences.append(name)
     assert not differences,('Changed complete generated58 sources',differences)
     for current,prior in [('unchanged_donor_objects','donor_objects'),('donor_modules','donor_modules'),('ttutil_modules','ttutil_modules'),('ttutil_library','ttutil_library'),('donor_flags','donor_flags')]:assert emission[current]==identity[prior],('Changed actual provider bytes/policy',current)
     item.update(status='CURRENT59_PRIOR58_COMPLETE_SOURCES_PROVIDER_OBJECT_INPUT_POLICY_IDENTICAL_PASS',actual_old_BUILD_member=prefix+'BUILD.json',actual_old_BUILD_sha256=H(raw),actual_old_source=old.get('project',{}),actual_current_emission=emission,complete_generated_sources_exact=True,provider_bytes_from_current_protected_original_provider_equal_original_admitted_BUILD_digests=True)
    except Exception as error:item.update(status='FAILED_SOURCE_PRESERVATION_NOT_A_MODEL_RESULT',error=repr(error),traceback=traceback.format_exc())
    save();print(row['name'],item['status'],item.get('error',''),flush=True)
  assert not q['blocked_calls'] and g('rev-parse','HEAD').decode().strip()==head and not g('status','--porcelain=v1','--untracked-files=all','--ignored')
  q['status']='CURRENT59_ALL_SIX_PRIOR58_COMPLETE_SOURCE_PROVIDER_OBJECT_INPUT_POLICY_BINDINGS_PASS' if all(v['status'].endswith('IDENTICAL_PASS') for v in q['contexts']) else 'CURRENT59_PRIOR58_SOURCE_PRESERVATION_FAILURES_RETAINED'
 finally:subprocess.Popen=original;save()
 if not q['status'].endswith('BINDINGS_PASS'):raise SystemExit(1)


if __name__=='__main__':main()
