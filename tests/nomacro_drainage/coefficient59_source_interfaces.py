"""Eight actual clock/month source interfaces with compiler/model calls forbidden."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water'),str(R/'tests/nomacro_drainage')]
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for k in ['reference','inputs','output','report']:p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--optimization',choices=['O0','O2'],default='O0');a=p.parse_args();g=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=g('rev-parse','HEAD').decode().strip();assert not g('status','--porcelain=v1','--untracked-files=all','--ignored')
 assert a.output.is_dir() and not list(a.output.iterdir()) and not a.report.exists()
 from experimental_project import load
 from coefficient59_policies import policies
 from coefficient58_cde_source import validate_sources as cde_source
 from coefficient58_water_clock import validate_sources as water_source
 from coefficient59_cde_water_clock import validate_sources as cde_water_source
 import daily_host
 raw=(a.inputs/'SOURCE.json').read_bytes();rows=json.loads(raw)['rows'];assert len(rows)==8
 q=dict(status='RUNNING_ACTUAL59_SOURCE_ONLY_INTERFACES',actual_source=head,actual_method_indexed_sha256=H(g('cat-file','blob',head+':'+Path(__file__).relative_to(R).as_posix())),actual_method_working_sha256=H(Path(__file__).read_bytes()),actual_input_manifest_sha256=H(raw),optimization=a.optimization,contexts=[],blocked_calls=[],compiler_executions=0,model_executions=0,canonical_admission=False)
 save=lambda:a.report.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8')
 original=subprocess.Popen
 def guarded(cmd,*args,**kwargs):
  if not isinstance(cmd,(list,tuple)) or Path(str(cmd[0])).stem.lower()!='git':q['blocked_calls'].append(str(cmd));raise AssertionError('Compiler/model forbidden in source-only interface qualification')
  return original(cmd,*args,**kwargs)
 subprocess.Popen=guarded
 try:
  for i,row in enumerate(rows):
   item=dict(name=row['name']);q['contexts'].append(item);target=a.output/('c'+str(i));target.mkdir();started=time.perf_counter();save()
   try:
    inputs=a.inputs/row['name']
    for name,digest in row['inventory'].items():assert H((inputs/name).read_bytes())==digest
    soil,water=policies(inputs);project=load(inputs,original_output=True,soil_table_policy=soil,water_polish_policy=water);item.update(actual_input_inventory=dict(project.input_inventory),soil_policy=soil,water_policy=water)
    emission=daily_host.build(a.reference,target,budget_retry=True,runtime_checkpoint=True,kernel_opt=a.optimization,donor_opt=a.optimization,project=project,source_only=True)
    assert emission['compiler_executions']==emission['model_executions']==0 and emission['actual_head']==head
    item['emission']=emission
    for name,digest in emission['generated'].items():assert H((target/name).read_bytes())==digest
    cde_source(target,project);water_source(target,a.reference,project);cde_water_source(target,a.reference,project)
    item.update(status='ACTUAL59_SOURCE_ONLY_COMPLETE_INTERFACE_PASS_NOT_RUNTIME_QUALIFIED',exact_parent_CDE_stock_and_clock_source_checks=True)
   except Exception as error:item.update(status='FAILED59_SOURCE_INTERFACE_NOT_A_MODEL_RESULT',error=repr(error),traceback=traceback.format_exc())
   item['seconds']=time.perf_counter()-started;save();print(row['name'],item['status'],item.get('error',''),flush=True)
  assert not q['blocked_calls'] and g('rev-parse','HEAD').decode().strip()==head and not g('status','--porcelain=v1','--untracked-files=all','--ignored')
  q['status']='EIGHT_ACTUAL59_SOURCE_ONLY_INTERFACES_PASS_NOT_RUNTIME_QUALIFIED' if all(v['status'].startswith('ACTUAL59_SOURCE_ONLY_COMPLETE_INTERFACE_PASS') for v in q['contexts']) else 'SOURCE_ONLY59_INTERFACE_FAILURES_RETAINED_NOT_RUNTIME_QUALIFIED'
 finally:subprocess.Popen=original;save()
 if not q['status'].startswith('EIGHT_ACTUAL59'):raise SystemExit(1)


if __name__=='__main__':main()
