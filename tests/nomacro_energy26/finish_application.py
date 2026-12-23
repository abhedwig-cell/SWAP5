"""Read retained actual primary/cold bytes; run only a missing named cold suffix."""
import argparse,copy,json,subprocess,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from app.soil_energy26 import original_project as model
from tests.nomacro_energy26.reference import local_reader,period_reader,native_state,read_events
from app.soil_energy08.protocol import frames

def finish(p,days=4,positive_fork=2,post_fork=3):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 full=p/'full';primary=[json.loads(r) for r in (full/'daily.jsonl').read_text().splitlines()];assert len(primary)==days and all(r['committed'] for r in primary)
 fork=full/f'accepted-column-1-day-{positive_fork}.zip';assert native_state(fork)[0]>0
 reports={};source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip();methods={}
 for name,factory in [('local',local_reader),('period',period_reader)]:
  fn,body,inverse=factory();methods[name]=fn;(p/('REFERENCE_'+name+'.py')).write_bytes(body);(p/('REFERENCE_'+name+'_INVERSE.json')).write_text(json.dumps(inverse,indent=2)+'\n')
 for kind,start in [('full',0),('cold',positive_fork),('cold-bare',post_fork)]:
  if kind!='full' and not (p/kind).exists():model.run(p/'energy',p/'case',p/'energy26.dat',p/kind,days,restart=full/f'accepted-column-1-day-{start}.zip',restart_day=start)
  origin=None if not start else full/f'accepted-column-1-day-{start}.zip'
  directory=p/kind/'original';kwargs={} if not start else dict(initial_temperature=native_state(origin)[1])
  if kind=='cold-bare':assert native_state(origin)[0]==0;kwargs['allow_bare_only']=True
  local=methods['local'](directory,**kwargs);period=methods['period'](directory,initial_native=origin,final_native=p/kind/f'accepted-column-1-day-{days}.zip')
  reports[kind]=dict(local=local,period=period,events=read_events(directory))
  if start:
   hot=list(frames(full/'original/energy08-trace.txt'));cut=hot[0][0]+start
   assert [f for f in hot if f[0]>=cut-1e-8]==list(frames(directory/'energy08-trace.txt'))
   def trace(path,block):
    lines=path.read_text().splitlines();assert len(lines)%block==0
    return [lines[i:i+block] for i in range(0,len(lines),block)]
   dormant_selector_differences=0
   for name,block in [('energy24-surface.txt',4),('energy24-original-input.txt',4),('energy24-inventory.txt',1)]:
    a=trace(full/'original'/name,block);b=trace(directory/name,block)
    a=[r for r in a if float(r[0].split()[1])>=cut-1e-8]
    # Surface sequence numbers restart in a fresh native worker; all physical
    # fields stay exact. Preserve original headers, compare only declared IDs.
    if name=='energy24-surface.txt':
     a=[[r[0].rsplit(' ',1)[0],*r[1:]] for r in a];b=[[r[0].rsplit(' ',1)[0],*r[1:]] for r in b]
    if name=='energy24-original-input.txt':
     for left,right in zip(a,b):
      h,j=left[0].split(),right[0].split()
      if h!=j:
       # Original cold bare initialization has SW_INTER0; hot retains3.
       # Both inputs already passed the independent exact zero-canopy/root
       # gates. Preserve the actual distinct selector labels in the report.
       assert kind=='cold-bare' and h[6:]==j[6:]==['0','F'] and h[5]=='3' and j[5]=='0'
       h[5]=j[5];assert h==j and left[1:]==right[1:]
       left[0]=right[0];dormant_selector_differences+=1
    assert a==b,name
   for day in range(start+1,days+1):
    with zipfile.ZipFile(full/f'accepted-column-1-day-{day}.zip') as a,zipfile.ZipFile(p/kind/f'accepted-column-1-day-{day}.zip') as b:
     assert all(a.read(n)==b.read(n) for n in model.host.CHECKPOINT_FILES)
   reports[kind]['complete_native_and_physical_suffix_exact']=True
   reports[kind]['dormant_original_SW_INTER_hot3_cold0_labels']=dormant_selector_differences
 binding=json.loads((full/'BINDING.json').read_bytes());wrong=copy.deepcopy(binding);wrong['energy_model']['contract']='original-daily-simple-crop-finite-rutter-water-energy24-v1'
 try:model.host.verify_checkpoint(fork,positive_fork,wrong,p/'wrong-model-origin')
 except ValueError as ex:refusal=str(ex)
 else:raise AssertionError('E24 contract accepted E26 checkpoint')
 result=dict(status='LOCAL_COMPLETE_ENERGY_WITH_ORIGINAL_CROP_LOSS_AND_NATIVE_COLD_PASS',actual_reader_source=source,actual_binary_source=json.loads((p/'energy/BUILD.json').read_bytes())['actual_source'],reports=reports,primary_days_reexecuted=0,original_legacy_compiles=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,strict_private_B1_workspace_restoration=False,wrong_model_refusal=refusal,excluded_pair_actual_selections=0)
 (p/'APPLICATION_RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='reports'}));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();finish(a.output.resolve())
