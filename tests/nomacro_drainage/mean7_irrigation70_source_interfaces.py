"""Observe real current source emission with compiler/model process creation blocked."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'))
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for name in ('inputs','reference','output','report'):p.add_argument('--'+name,required=True,type=Path)
 p.add_argument('--parent-mean2',action='store_true');p.add_argument('--water-polish-policy',default='strict-water-always-polish-v1');a=p.parse_args()
 g=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=g('rev-parse','HEAD').decode().strip();assert not g('status','--porcelain=v1','--untracked-files=all','--ignored')
 assert a.output.is_dir() and not list(a.output.iterdir()) and not a.report.exists()
 raw=(a.inputs/'INPUTS.json').read_bytes();manifest=json.loads(raw);assert len(manifest['cases']) in (9,18)
 from experimental_project import load
 import daily_host
 q=dict(status='RUNNING_ACTUAL_FIXED_IRRIGATION70_SOURCE_ONLY_OBSERVER',actual_source=head,manifest_sha256=H(raw),source_only_mean2_parent=a.parent_mean2,contexts=[],blocked_calls=[],compiler_executions=0,model_executions=0,canonical_admission=False)
 save=lambda:a.report.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8')
 old=subprocess.Popen
 def guarded(cmd,*args,**kwargs):
  if not isinstance(cmd,(list,tuple)) or Path(str(cmd[0])).stem.lower()!='git':q['blocked_calls'].append(str(cmd));raise AssertionError('Compiler/model forbidden in source-only70')
  return old(cmd,*args,**kwargs)
 subprocess.Popen=guarded
 try:
  for i,item in enumerate(manifest['cases']):
   source=a.inputs/item['name'];assert all(H((source/n).read_bytes())==pin for n,pin in item['input_inventory'].items())
   target=a.output/('c'+str(i));target.mkdir();case=source
   if a.parent_mean2:
    case=target/'input';case.mkdir()
    for name,pin in item['input_inventory'].items():
     b=(source/name).read_bytes()
     if name=='swap.swp':
      from mean7_irrigation70_inputs import control
      b=control(b.decode('cp1252'),'SWKMEAN',2).encode('cp1252')
     dest=case/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
   row=dict(name=item['name'],kind=item['kind'],irtype=item['irtype'],external=item['external']);q['contexts'].append(row);started=time.perf_counter()
   try:
    project=load(case,original_output=True,soil_table_policy='original-tspack-v1',water_polish_policy='strict-water-always-polish-v1' if a.parent_mean2 else a.water_polish_policy)
    bundle=target/'bundle';bundle.mkdir()
    emitted=daily_host.build(a.reference,bundle,budget_retry=True,runtime_checkpoint=True,kernel_opt='O0',donor_opt='O0',project=project,source_only=True)
    assert emitted['actual_head']==head and emitted['compiler_executions']==emitted['model_executions']==0
    assert all(H((bundle/n).read_bytes())==pin for n,pin in emitted['generated'].items())
    row.update(status='ACTUAL_SOURCE_EMITTED_NOT_RUNTIME_QUALIFIED',emission=emitted)
   except (ValueError,AssertionError) as error:row.update(status='ACTUAL_SOURCE_REFUSED_BEFORE_COMPILER_NOT_RUNTIME_QUALIFIED',reason=str(error),error_type=type(error).__name__,traceback=traceback.format_exc())
   row['seconds']=time.perf_counter()-started;save();print(row['name'],row['status'],row.get('reason',''),flush=True)
  assert not q['blocked_calls'] and g('rev-parse','HEAD').decode().strip()==head and not g('status','--porcelain=v1','--untracked-files=all','--ignored')
  q.update(status='ACTUAL_FIXED_IRRIGATION70_SOURCE_OUTCOMES_RETAINED_NOT_RUNTIME_QUALIFIED',emitted=sum('emission' in row for row in q['contexts']))
 finally:subprocess.Popen=old;save()
 print(q['status'],q.get('emitted'),flush=True)

if __name__=='__main__':main()
