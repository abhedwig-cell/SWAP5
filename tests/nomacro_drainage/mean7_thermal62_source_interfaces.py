"""Observe actual thermal-domain refusal or source-only emission; forbid model/compiler."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'));H=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for n in ('inputs','reference','output','report'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--expect-thermal-refusal',action='store_true');a=p.parse_args();g=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=g('rev-parse','HEAD').decode().strip();assert not g('status','--porcelain=v1','--untracked-files=all','--ignored') and a.output.is_dir() and not list(a.output.iterdir()) and not a.report.exists()
 from experimental_project import load
 import daily_host
 raw=(a.inputs/'INPUTS.json').read_bytes();manifest=json.loads(raw);assert len(manifest['cases'])==16
 q=dict(status='RUNNING_THERMAL_MEAN7_SOURCE_PREFLIGHT',actual_source=head,actual_inputs_sha256=H(raw),contexts=[],blocked_calls=[],compiler_executions=0,model_executions=0,canonical_admission=False)
 save=lambda:a.report.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');old=subprocess.Popen
 def guarded(cmd,*args,**kw):
  if not isinstance(cmd,(list,tuple)) or Path(str(cmd[0])).stem.lower()!='git':q['blocked_calls'].append(str(cmd));raise AssertionError('Compiler/model forbidden in thermal62 source preflight')
  return old(cmd,*args,**kw)
 subprocess.Popen=guarded
 try:
  for i,item in enumerate(manifest['cases']):
   row=dict(name=item['name']);q['contexts'].append(row);root=a.inputs/item['name'];target=a.output/('c'+str(i));target.mkdir();save()
   assert all(H((root/n).read_bytes())==pin for n,pin in item['input_inventory'].items())
   try:
    project=load(root,original_output=True)
    emission=daily_host.build(a.reference,target,budget_retry=True,runtime_checkpoint=True,kernel_opt='O0',donor_opt='O0',project=project,source_only=True)
    assert emission['actual_head']==head and emission['compiler_executions']==emission['model_executions']==0
    assert all(H((target/n).read_bytes())==pin for n,pin in emission['generated'].items())
    row.update(status='SOURCE_INTERFACE_EMITTED_NOT_RUNTIME_QUALIFIED',emission=emission)
   except ValueError as error:row.update(status='CURRENT_DOMAIN_REFUSAL_BEFORE_COMPILER_NOT_PHYSICAL_FAILURE',error=str(error),traceback=traceback.format_exc())
   save();print(item['name'],row['status'],row.get('error',''),flush=True)
  assert not q['blocked_calls'] and g('rev-parse','HEAD').decode().strip()==head and not g('status','--porcelain=v1','--untracked-files=all','--ignored')
  if a.expect_thermal_refusal:
   assert all(v['status']=='CURRENT_DOMAIN_REFUSAL_BEFORE_COMPILER_NOT_PHYSICAL_FAILURE' and v['error']==('Outside first explicit mean7 composition: SWHEA' if item['kind']=='water' else 'Outside first mean7 constituent61 composition: SWHEA') for v,item in zip(q['contexts'],manifest['cases']))
   q['status']='ALL_SIXTEEN_ACTUAL_THERMAL_SCOPE_REFUSALS_RETAINED_ZERO_COMPILER_ZERO_MODEL'
  else:
   assert all(v['status']=='SOURCE_INTERFACE_EMITTED_NOT_RUNTIME_QUALIFIED' for v in q['contexts']);q['status']='SIXTEEN_THERMAL_MEAN7_SOURCE_INTERFACES_EMITTED_RUNTIME_UNQUALIFIED'
 finally:subprocess.Popen=old;save()
 print(q['status'],flush=True)
if __name__=='__main__':main()
