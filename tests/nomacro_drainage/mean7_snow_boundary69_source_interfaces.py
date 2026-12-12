"""Actual source-only boundary interface emission; every non-Git child is forbidden."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'));H=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for key in ['manifest','input-root','reference','output','report']:p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--parent-mean2',action='store_true');p.add_argument('--optimization',choices=('O0','O2'),default='O0');a=p.parse_args();g=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=g('rev-parse','HEAD').decode().strip();assert not g('status','--porcelain=v1','--untracked-files=all','--ignored')
 assert a.output.is_dir() and not list(a.output.iterdir()) and not a.report.exists()
 from experimental_project import load,switches
 import daily_host
 raw=a.manifest.read_bytes();manifest=json.loads(raw);assert len(manifest['cases']) == 12
 q=dict(status='RUNNING_ACTUAL_SNOW_LOWER_BOUNDARY69_SOURCE_INTERFACES',actual_source=head,actual_manifest_sha256=H(raw),source_only_mean2_baseline=a.parent_mean2,selected_source_contexts=len(manifest['cases']),contexts=[],blocked_calls=[],compiler_executions=0,model_executions=0,canonical_admission=False)
 save=lambda:a.report.write_bytes(json.dumps(q,indent=2).encode()+b'\n');old=subprocess.Popen
 def guarded(cmd,*args,**kwargs):
  if not isinstance(cmd,(tuple,list)) or Path(str(cmd[0])).stem.lower()!='git':q['blocked_calls'].append(str(cmd));raise AssertionError('Compiler/model forbidden in snow_boundary69 source-only preflight')
  return old(cmd,*args,**kwargs)
 subprocess.Popen=guarded
 try:
  for i,item in enumerate(manifest['cases']):
   source=a.input_root/item['name'];pins=item['mean2_source_only_inventory' if a.parent_mean2 else 'input_inventory'];assert all(H((source/n).read_bytes())==pin for n,pin in pins.items())
   target=a.output/('c'+str(i));target.mkdir();row=dict(name=item['name'],bottom=item['bottom'],kind=item['kind'],crop=item['crop'],crop_type=item['crop_type']);q['contexts'].append(row);save();started=time.perf_counter()
   try:
    assert switches((source/'swap.swp').read_text(encoding='cp1252'))['SWKMEAN']==(2 if a.parent_mean2 else 7)
    project=load(source,original_output=True,soil_table_policy='original-tspack-v1',water_polish_policy='strict-water-always-polish-v1')
    # Exact existing public run_water profile; the water-only bottom1 route
    # deliberately retains its daily guard instead of the other bottom receipts.
    from implicit_groundwater_state import enabled as implicit_groundwater
    from experimental_project import inspect
    budget_retry=project.solute or project.age or implicit_groundwater(project) or inspect(project.input_directory)['boundary']['SWBOTB'] != 1
    emitted=daily_host.build(a.reference,target,budget_retry=budget_retry,runtime_checkpoint=True,kernel_opt=a.optimization,donor_opt=a.optimization,project=project,source_only=True)
    assert emitted['actual_head']==head and emitted['compiler_executions']==emitted['model_executions']==0
    assert all(H((target/n).read_bytes())==pin for n,pin in emitted['generated'].items())
    row.update(status='ACTUAL_BOUNDARY_SOURCE_EMITTED_NOT_RUNTIME_QUALIFIED',actual_public_budget_retry=budget_retry,emission=emitted)
   except (ValueError,AssertionError) as error:row.update(status='ACTUAL_BOUNDARY_SOURCE_REFUSAL_BEFORE_COMPILER_NOT_RUNTIME_QUALIFIED',error_type=type(error).__name__,reason=str(error),traceback=traceback.format_exc())
   row['seconds']=time.perf_counter()-started;assert all(H((source/n).read_bytes())==pin for n,pin in pins.items());save();print(row['name'],row['status'],row.get('reason',''),flush=True)
  assert not q['blocked_calls'] and g('rev-parse','HEAD').decode().strip()==head and not g('status','--porcelain=v1','--untracked-files=all','--ignored')
  q['emitted']=sum('emission' in v for v in q['contexts']);q['refused']=len(manifest['cases'])-q['emitted'];q['status']='ACTUAL_SELECTED_BOUNDARY_SOURCE_INTERFACE_OUTCOMES_RETAINED_NOT_RUNTIME_QUALIFIED'
 except Exception as error:q.update(status='FAILED_ACTUAL_BOUNDARY_SOURCE_INTERFACE_OBSERVER_NOT_RUNTIME_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
 finally:subprocess.Popen=old;save()
 print(q['status'],q.get('emitted'),q.get('refused'),flush=True)
if __name__=='__main__':main()
