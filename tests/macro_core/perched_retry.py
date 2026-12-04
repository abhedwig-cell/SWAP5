"""One original own context, existing one-iteration negative control with perched option."""
import argparse,json
from pathlib import Path
from run import command,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--reference',type=Path,required=True);p.add_argument('--result-dir',type=Path,required=True);a=p.parse_args()
 d=json.loads(a.reference.read_text());assert d['complete']and d['perched_jacobian_enabled'];assert sha(d['executable'])==d['executable_sha256']
 out=a.result_dir.resolve();out.mkdir(parents=True,exist_ok=False);argv=list(next(iter(d['runs'].values()))['argv']);assert len(argv)in(29,30)and argv[28]=='perched-jacobian'
 if len(argv)==30:assert argv[29]=='origin-aware-rain-clock'
 argv[19]='matrix-retry';argv[4]=str(out/'final.bin');c=command(argv,out,20)
 r={k:d[k]for k in('macro_hydraulic_profile','perched_jacobian_enabled','optimization','executable','executable_sha256','isolated_continuation_origin')}
 r['origin_aware_rain_clock']=d.get('origin_aware_rain_clock',False)
 r.update(scope='Actual existing one-iteration negative control, retained backend smaller retry versus fresh direct, with same enabled perched option. Not a natural30iteration refusal claim.',reference_receipt_sha256=sha(a.reference),runs={'negative-retry-direct':c},complete=False)
 (out/'result.json').write_text(json.dumps(r,indent=2)+'\n');assert c['returncode']==0,(c['stdout'][-1000:],c['stderr'][-1000:])
 before=out/'final.bin-before.bin';after=out/'final.bin-after.bin';retry=out/'final.bin-retry.bin';direct=out/'final.bin-direct-small.bin'
 assert before.read_bytes()==after.read_bytes()and retry.read_bytes()==direct.read_bytes()
 r.update(complete=True,files={f.name:dict(bytes=f.stat().st_size,sha256=sha(f))for f in out.glob('*.bin')});(out/'result.json').write_text(json.dumps(r,indent=2)+'\n');print(r['optimization'],r['complete'])
if __name__=='__main__':main()
