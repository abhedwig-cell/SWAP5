"""Selected original source-onset candidate: actual rollback/retry and own cold."""
import argparse,json,struct
from pathlib import Path
from run import command,sha
from certified_original_period import Inventory,rows

def main():
 p=argparse.ArgumentParser()
 for k in ('reference','initial','result-dir'):p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();d=json.loads(a.reference.read_text());assert d['complete'];base=list(d['run']['argv']);assert len(base)in(32,34)
 changed_model=len(base)==34
 if changed_model:assert base[33]in('phase-transfer','wall-transfer')
 parameter_id=509801 if changed_model and base[33]=='wall-transfer' else 509701 if changed_model else 509601
 out=a.result_dir.resolve();out.mkdir(parents=True,exist_ok=False)
 r=dict(scope='Same actual original context: explicit1Newton/no-retry negative, retained-backend ordinary smaller retry vs fresh direct, then own cold across next outer step. Ordinary acceptance budgets unchanged; not a natural30Newton refusal claim.',optimization=d['optimization'],parameter_id=parameter_id,reference_sha256=sha(a.reference),runs={},complete=False)
 def persist():(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
 def execute(key,argv):
  c=command(argv,out,20);r['runs'][key]=c;persist();assert c['returncode']==0,(key,c['stdout'][-1500:],c['stderr'][-1500:]);return c
 argv=base.copy();argv[19]='matrix-retry';argv[4]=str(out/'retry.bin');execute('reject-retry-direct',argv)
 assert(out/'retry.bin-before.bin').read_bytes()==(out/'retry.bin-after.bin').read_bytes()
 assert(out/'retry.bin-retry.bin').read_bytes()==(out/'retry.bin-direct-small.bin').read_bytes()
 argv=base.copy();argv[4]=str(out/'hot.bin');argv[25]=format(float(base[25])+.002,'.17g');execute('hot',argv)
 first=out/'hot.bin-first-accepted.bin';raw=first.read_bytes();clock=struct.unpack_from('<d',raw,88)[0];assert clock==float(base[25])
 cold=argv.copy();cold[4]=str(out/'cold.bin');cold[5]=str(first);cold[26]=format(clock,'.17g')
 if changed_model:cold[33]='wall-native' if parameter_id==509801 else 'phase-native'
 execute('cold',cold)
 assert(out/'cold.bin-restored-initial.bin').read_bytes()==raw and(out/'hot.bin').read_bytes()==(out/'cold.bin').read_bytes()
 inv=Inventory(a.initial,parameter_id);checks={}
 for label in ('hot','cold'):
  c=r['runs'][label];rr=rows(c['stdout'])[-1];origin=out/'hot.bin-transferred-model.bin'if changed_model and label=='hot'else Path(c['argv'][5]);checks[label]=inv(Path(c['argv'][4]))-inv(origin)-rr[3]+rr[4];assert abs(checks[label])<=1e-9
 r.update(complete=True,independent_inventory_residual_cm=checks,files={f.name:dict(bytes=f.stat().st_size,sha256=sha(f))for f in out.glob('*.bin')},canonical_admitted=False,full_macro_goal_achieved=False);persist();print(d['optimization'],'SOURCE_WINDOW_ROLLBACK_RETRY_OWN_COLD_PASS',checks)
if __name__=='__main__':main()
