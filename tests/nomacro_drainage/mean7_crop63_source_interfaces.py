"""Observe real crop-composition source emission or refusal; forbid compilation."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,traceback
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'));H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser()
 for key in ['inputs','reference','output','report']:p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--expect-current-refusal',action='store_true');a=p.parse_args()
 g=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=g('rev-parse','HEAD').decode().strip();assert not g('status','--porcelain=v1','--untracked-files=all','--ignored')
 assert a.output.is_dir() and not list(a.output.iterdir()) and not a.report.exists()
 from experimental_project import load
 import daily_host
 raw=(a.inputs/'INPUTS.json').read_bytes();manifest=json.loads(raw);assert len(manifest['cases'])==14
 q=dict(status='RUNNING_ACTUAL_CROP63_SOURCE_PREFLIGHT',actual_source=head,actual_inputs_sha256=H(raw),contexts=[],compiler_executions=0,model_executions=0,blocked_calls=[],canonical_admission=False)
 def save():a.report.write_bytes(json.dumps(q,indent=2).encode()+b'\n')
 old=subprocess.Popen
 def guarded(cmd,*args,**kwargs):
  if not isinstance(cmd,(tuple,list)) or Path(str(cmd[0])).stem.lower()!='git':q['blocked_calls'].append(str(cmd));raise AssertionError('Compiler/model forbidden in crop63 source preflight')
  return old(cmd,*args,**kwargs)
 subprocess.Popen=guarded
 try:
  for i,item in enumerate(manifest['cases']):
   source=a.inputs/item['name'];assert all(H((source/name).read_bytes())==pin for name,pin in item['input_inventory'].items())
   target=a.output/('c'+str(i));target.mkdir();row=dict(name=item['name']);q['contexts'].append(row);save()
   try:
    project=load(source,original_output=True)
    row.update(status='SOURCE_INTERFACE_EMITTED_NOT_RUNTIME_QUALIFIED',emission=daily_host.build(a.reference,target,budget_retry=True,runtime_checkpoint=True,kernel_opt='O0',donor_opt='O0',project=project,source_only=True))
    assert row['emission']['actual_head']==head and row['emission']['compiler_executions']==row['emission']['model_executions']==0
   except ValueError as error:row.update(status='CURRENT_DOMAIN_REFUSAL_BEFORE_COMPILER_NOT_PHYSICAL_FAILURE',error=str(error),traceback=traceback.format_exc())
   save();print(item['name'],row['status'],row.get('error',''),flush=True)
  assert not q['blocked_calls'] and g('rev-parse','HEAD').decode().strip()==head and not g('status','--porcelain=v1','--untracked-files=all','--ignored')
  if a.expect_current_refusal:
   assert all(v['status']=='CURRENT_DOMAIN_REFUSAL_BEFORE_COMPILER_NOT_PHYSICAL_FAILURE' and 'SWCROP' in v['error'] for v in q['contexts'])
   q['status']='FOURTEEN_ACTUAL_CURRENT_CROP_MEAN7_DOMAIN_REFUSALS_RETAINED_ZERO_COMPILER_ZERO_MODEL'
  else:
   assert all(v['status']=='SOURCE_INTERFACE_EMITTED_NOT_RUNTIME_QUALIFIED' for v in q['contexts']);q['status']='FOURTEEN_CURRENT_CROP_SOURCE_INTERFACES_EMITTED_RUNTIME_UNQUALIFIED'
 except Exception as error:
  q.update(status='FAILED_ACTUAL_CROP_SOURCE_PREFLIGHT_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:subprocess.Popen=old;save()
 print(q['status'],flush=True)
if __name__=='__main__':main()
