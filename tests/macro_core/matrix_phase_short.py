"""One fixed own509701trajectory from the qualified transfer through next day."""
import argparse,json,struct,subprocess
from pathlib import Path
from run import command,sha
from certified_original_period import Inventory,rows

def main():
 p=argparse.ArgumentParser()
 for k in ('reference','initial','result-dir'):p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();d=json.loads(a.reference.read_text());assert d['complete']and d['audits_complete']
 argv=list(d['run']['argv']);assert len(argv)==34 and argv[33]=='phase-transfer'
 origin=a.reference.parent/'diagnostic.bin';assert sha(origin)==d['files'][origin.name]['sha256']
 start=struct.unpack_from('<d',origin.read_bytes(),88)[0];assert 300<start<301
 out=a.result_dir.resolve();out.mkdir(parents=True,exist_ok=False)
 argv[4]=str(out/'hot.bin');argv[5]=str(origin);argv[26]=format(start,'.17g');argv[25]=format(301.002,'.17g');argv[33]='phase-native'
 r=dict(scope='One fixed actual original forcing continuation of own509701from accepted transfer result to301.002, plus exact own301cold. Not an original-initial period or field-equivalence claim.',optimization=d['optimization'],parameter_id=509701,reference_sha256=sha(a.reference),origin_sha256=sha(origin),runs={},complete=False)
 def persist():(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
 def execute(label,args):
  try:c=command(args,out,20)
  except subprocess.TimeoutExpired as e:
   r.update(outcome='CENSORED_WALL_20',censored_route=label);r['runs'][label]=dict(argv=args,returncode=None,censored=True)
   for stream,content in [('stdout',e.stdout),('stderr',e.stderr)]:
    (out/(label+'-'+stream+'.bin')).write_bytes(content if isinstance(content,bytes)else(content or '').encode())
   persist();return False
  r['runs'][label]=c;persist()
  if c['returncode']:r.update(outcome='MODEL_REFUSAL',failed_route=label);persist();return False
  return True
 if not execute('hot',argv):print(d['optimization'],r['outcome']);return
 inv=Inventory(a.initial,509701);rr=rows(r['runs']['hot']['stdout']);stock0=inv(origin)
 r['maximum_hot_interval_inventory_residual_cm']=max(abs(x[2]-stock0-x[3]+x[4])for x in rr)
 last=rr[-1];r['independent_hot_native_inventory_residual_cm']=inv(out/'hot.bin')-stock0-last[3]+last[4]
 assert max(r['maximum_hot_interval_inventory_residual_cm'],abs(r['independent_hot_native_inventory_residual_cm']))<=1e-9
 checkpoint=out/'hot.bin-day-301.bin';cold=argv.copy();cold[4]=str(out/'cold.bin');cold[5]=str(checkpoint);cold[26]='301'
 if not execute('cold',cold):print(d['optimization'],r['outcome']);return
 assert(out/'cold.bin-restored-initial.bin').read_bytes()==checkpoint.read_bytes()
 assert(out/'cold.bin').read_bytes()==(out/'hot.bin').read_bytes()
 r.update(complete=True,outcome='COMPLETED',files={f.name:dict(bytes=f.stat().st_size,sha256=sha(f))for f in out.glob('*.bin')},canonical_admitted=False,full_macro_goal_achieved=False);persist();print(d['optimization'],'MATRIX_PHASE_OWN_SHORT_AND_COLD_PASS',r['independent_hot_native_inventory_residual_cm'])
if __name__=='__main__':main()
