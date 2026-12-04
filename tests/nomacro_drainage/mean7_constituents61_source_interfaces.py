"""Actual source-only interface preflight; forbid every non-Git child process."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water')]
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for key in ['reference','inputs','output','report']:p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--expect-current-refusal',action='store_true');p.add_argument('--parent-mean2',action='store_true');a=p.parse_args();g=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=g('rev-parse','HEAD').decode().strip();assert not g('status','--porcelain=v1','--untracked-files=all','--ignored') and a.output.is_dir() and not list(a.output.iterdir()) and not a.report.exists()
 from experimental_project import load,switches
 import daily_host
 raw=(a.inputs/'INPUTS.json').read_bytes();manifest=json.loads(raw);assert len(manifest['cases'])==6
 q=dict(status='RUNNING_MEAN7_CONSTITUENT61_SOURCE_ONLY_PREFLIGHT',actual_source=head,actual_input_manifest_sha256=H(raw),expect_current_refusal=a.expect_current_refusal,source_only_mean2_parent=a.parent_mean2,contexts=[],blocked_calls=[],compiler_executions=0,model_executions=0,canonical_admission=False)
 save=lambda:a.report.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');old=subprocess.Popen
 def guarded(cmd,*args,**kwargs):
  if not isinstance(cmd,(list,tuple)) or Path(str(cmd[0])).stem.lower()!='git':q['blocked_calls'].append(str(cmd));raise AssertionError('Compiler/model forbidden in constituent61 source preflight')
  return old(cmd,*args,**kwargs)
 subprocess.Popen=guarded
 try:
  for i,row in enumerate(manifest['cases']):
   item=dict(name=row['name']);q['contexts'].append(item);target=a.output/('c'+str(i));target.mkdir();started=time.perf_counter();save()
   try:
    inputs=a.inputs/row['name']
    for name,pin in row['input_inventory'].items():assert H((inputs/name).read_bytes())==pin
    item['actual_SWKMEAN']=switches((inputs/'swap.swp').read_text(encoding='cp1252'))['SWKMEAN'];assert item['actual_SWKMEAN']==(2 if a.parent_mean2 else 7)
    project=load(inputs,original_output=True);assert project.solute==(row['kind']!='age') and project.age==(row['kind']=='age')
    e=daily_host.build(a.reference,target,budget_retry=True,runtime_checkpoint=True,kernel_opt='O0',donor_opt='O0',project=project,source_only=True)
    assert e['actual_head']==head and e['compiler_executions']==e['model_executions']==0
    for name,pin in e['generated'].items():assert H((target/name).read_bytes())==pin
    item.update(status='ACTUAL_CONSTITUENT61_SOURCE_INTERFACE_PASS_NOT_RUNTIME_QUALIFIED',emission=e)
   except ValueError as error:
    item.update(status='ORIGINAL_CURRENT_DOMAIN_REFUSAL_BEFORE_COMPILER_NOT_A_PHYSICAL_MODEL_FAILURE',error=str(error),traceback=traceback.format_exc())
   item['seconds']=time.perf_counter()-started;save();print(row['name'],item['status'],item.get('error',''),flush=True)
  assert not q['blocked_calls'] and g('rev-parse','HEAD').decode().strip()==head and not g('status','--porcelain=v1','--untracked-files=all','--ignored')
  if a.expect_current_refusal:
   assert all(v['status'].startswith('ORIGINAL_CURRENT_DOMAIN_REFUSAL') and v['error']=='Outside first explicit mean7 composition: SWSOLU' for v in q['contexts'])
   q['status']='SIX_ORIGINAL_MEAN7_SWSOLU_SCOPE_REFUSALS_BEFORE_COMPILER_RETAINED_NOT_NATIVE_OR_MODEL_QUALIFICATION'
  else:
   assert all(v['status'].startswith('ACTUAL_CONSTITUENT61_SOURCE_INTERFACE_PASS') for v in q['contexts']);q['status']='SIX_CONSTITUENT61_SOURCE_INTERFACES_PASS_NOT_RUNTIME_QUALIFIED'
 finally:subprocess.Popen=old;save()
 print(q['status'],flush=True)


if __name__=='__main__':main()
