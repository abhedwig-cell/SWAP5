"""Fresh OS-process v5 native continuation using a fully verified coherent build."""
import argparse,json,sys,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests/macro_core'))
from run import FC,sha
from command import command
from composition import fixture
def main():
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 prior=json.loads(a.cache.read_bytes());assert prior['complete']and sha(FC)==prior['compiler_sha256']
 for row in prior['objects']:
  source=Path(row['source']);source=source if source.is_absolute()else ROOT/source
  assert sha(source)==row['source_sha256']and sha(row['object'])==row['object_sha256']
 original=Path(prior['objects'][-1]['source']);assert original.read_text()==fixture()
 exe=Path(prior['executable']);assert sha(exe)==prior['executable_sha256']
 out=a.output.resolve();assert ROOT not in out.parents;out.mkdir(parents=True,exist_ok=False)
 r=dict(source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),coherent_build_receipt_sha256=sha(a.cache),compiler_sha256=sha(FC),executable_sha256=sha(exe),harness_sha256=sha(__file__),compiler_calls=0,runs={},complete=False)
 def persist():(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
 for label,modes in [('exchange',('cold-write','cold-read')),('drainage',('cold-write-drainage','cold-read-drainage'))]:
  checkpoint=out/(label+'-checkpoint.bin');hot=out/(label+'-hot.bin');cold=out/(label+'-cold.bin')
  for mode,target in zip(modes,(hot,cold)):
   c=command([exe,mode,checkpoint,target],out,20);r['runs'][mode]=c;persist();assert c['returncode']==0,c
  assert hot.read_bytes()==cold.read_bytes(),label
 r.update(complete=True,actual_v5_own_cold_exact=True,files={p.name:dict(bytes=p.stat().st_size,sha256=sha(p))for p in out.glob('*.bin')},canonical_admitted=False,MACRO_INTEGRATED_READY=False);persist();print('CURRENT_V5_OWN_EXCHANGE_DRAINAGE_COLD_PASS')
if __name__=='__main__':main()
