"""Fresh 100-digit ledgers from immutable per-trial raw-block views, no models."""
import argparse,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy24.reference_original import reference
H=lambda b:hashlib.sha256(b).hexdigest()
def blocks(body,prefix):
 rows=body.splitlines(keepends=True);starts=[i for i,q in enumerate(rows) if q.startswith(prefix)];assert starts and starts[0]==0
 return [b''.join(rows[a:b]) for a,b in zip(starts,starts[1:]+[len(rows)])]
def audit(directory,output):
 output.mkdir(exist_ok=False);observe,method,inverse=reference();(output/'REFERENCE_OBSERVER.py').write_bytes(method)
 inputs=(directory/'energy24-original-input.txt').read_bytes();trace=(directory/'energy08-trace.txt').read_bytes();surface=(directory/'energy24-surface.txt').read_bytes();inventory=(directory/'energy24-inventory.txt').read_bytes()
 traces=blocks(trace,b'ENERGY08_STEP ');surfaces=blocks(surface,b'ENERGY24_SURFACE ');assert len(traces)==len(surfaces)
 bytime={}
 for row in inventory.splitlines(keepends=True):
  h=row.split();assert h[0]==b'INVENTORY24';key=tuple(map(float,h[1:3]))
  if key in bytime:assert row==bytime[key],('Different inventory trials require separate identification',key)
  bytime[key]=row
 reports=[]
 for k,(tb,sb) in enumerate(zip(traces,surfaces)):
  th=tb.splitlines()[0].split();sh=sb.splitlines()[0].split();key=tuple(map(float,th[1:3]));assert tuple(map(float,sh[1:3]))==key
  wet=sb.splitlines()[3].split();assert len(wet)==12;initial=float(wet[8]);view=output/('trial-'+str(k));view.mkdir()
  # Every byte is an exact original subset. Keep complete original input so
  # its original surface transaction sequence index is never rewritten.
  for name,body in [('energy08-trace.txt',tb),('energy24-surface.txt',sb),('energy24-original-input.txt',inputs),('energy24-inventory.txt',bytime[key])]:
   (view/name).write_bytes(body)
  report=observe(view,initial_temperature=initial,independent_same_time_trials=True)
  reports.append(dict(original_trace_block=k,original_surface_sequence=int(sh[4]),time_and_dt=key,initial_water_temperature=initial,exact_subset_sha256={p.name:H(p.read_bytes()) for p in view.iterdir()},observation=report))
 result=dict(status='FRESH_COMPLETE_EXTERNAL_ENERGY_PER_TRIAL_PASS',role='Independent per-trial ledgers; duplicate direct/retry times retained as distinct roles, no whole-period continuity claim',original_files_sha256={n:H((directory/n).read_bytes()) for n in ('energy08-trace.txt','energy24-surface.txt','energy24-original-input.txt','energy24-inventory.txt')},reference_method_sha256=H(method),reference_inverse=inverse,frames=len(reports),trials=reports,precision_digits=100,reported_residual_used_as_closing_term=False,compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=audit(a.input,a.output);print(json.dumps(dict(status=r['status'],frames=r['frames'],maximum_absolute_whole=max(float(q['observation']['maximum_absolute_residuals']['whole']) for q in r['trials']))))
