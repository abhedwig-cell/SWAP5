"""Source-only whole-interface preflight; all non-Git execution is forbidden."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys,time,traceback
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'app/hybrid_water')]
H=lambda b:hashlib.sha256(b).hexdigest()


def main():
 p=argparse.ArgumentParser()
 for key in ['reference','inputs','output','report']:p.add_argument('--'+key,type=Path,required=True)
 a=p.parse_args();g=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=g('rev-parse','HEAD').decode().strip();assert not g('status','--porcelain=v1','--untracked-files=all','--ignored')
 assert a.output.is_dir() and not list(a.output.iterdir()) and not a.report.exists()
 from experimental_project import load
 from mean7_table60 import describe
 import daily_host
 raw=(a.inputs/'INPUTS.json').read_bytes();rows=json.loads(raw)['cases'];assert len(rows)==3
 q=dict(status='RUNNING_MEAN7_SOURCE_ONLY_INTERFACES',actual_source=head,actual_input_manifest_sha256=H(raw),contexts=[],blocked_calls=[],compiler_executions=0,model_executions=0,canonical_admission=False)
 save=lambda:a.report.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');save();original=subprocess.Popen
 def guarded(cmd,*args,**kwargs):
  if not isinstance(cmd,(list,tuple)) or Path(str(cmd[0])).stem.lower()!='git':q['blocked_calls'].append(str(cmd));raise AssertionError('Compiler/model forbidden in mean7 source preflight')
  return original(cmd,*args,**kwargs)
 subprocess.Popen=guarded
 try:
  for i,row in enumerate(rows):
   target=a.output/('c'+str(i));target.mkdir();item=dict(name=row['name'],mean=row['mean']);q['contexts'].append(item);started=time.perf_counter()
   try:
    inputs=a.inputs/row['name']
    for path,pin in row['input_inventory'].items():assert H((inputs/path).read_bytes())==pin
    selected=describe(inputs,original_output=True)
    if selected is not None:item['mean7_input']=dict(nodes=selected['table'].nodes,heads=selected['table'].numh,table_sha256=selected['table'].sha256,parameter_owner=selected['parameter_owner'])
    project=load(inputs,original_output=True)
    emission=daily_host.build(a.reference,target,budget_retry=True,runtime_checkpoint=True,kernel_opt='O0',donor_opt='O0',project=project,source_only=True)
    assert emission['compiler_executions']==emission['model_executions']==0 and emission['actual_head']==head
    for path,pin in emission['generated'].items():assert H((target/path).read_bytes())==pin
    item.update(status='ACTUAL_MEAN7_SOURCE_INTERFACE_PASS_NOT_RUNTIME_QUALIFIED',emission=emission)
   except Exception as error:item.update(status='FAILED_MEAN7_SOURCE_INTERFACE_NOT_A_MODEL_RESULT',error=repr(error),traceback=traceback.format_exc())
   item['seconds']=time.perf_counter()-started;save();print(row['name'],item['status'],item.get('error',''),flush=True)
  assert not q['blocked_calls'] and g('rev-parse','HEAD').decode().strip()==head and not g('status','--porcelain=v1','--untracked-files=all','--ignored')
  q['status']='THREE_MEAN7_SOURCE_ONLY_INTERFACES_PASS_NOT_RUNTIME_QUALIFIED' if all(v['status'].startswith('ACTUAL_MEAN7_SOURCE_INTERFACE_PASS') for v in q['contexts']) else 'MEAN7_SOURCE_ONLY_INITIAL_REFUSALS_PRESERVED_NOT_RUNTIME_QUALIFIED'
 finally:subprocess.Popen=original;save()
 if not q['status'].startswith('THREE_'):raise SystemExit(1)


if __name__=='__main__':main()
