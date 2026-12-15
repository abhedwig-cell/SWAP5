"""Actual-source bounded PhaseV3 integration and admission checks; no seasonal claim."""
import argparse, hashlib, json, subprocess
from pathlib import Path

def run(build, population, out):
 out.mkdir(exist_ok=False, parents=True)
 b=json.loads((build/'BUILD_VEGETATION.json').read_text()); exe=Path(b['executable'])
 assert hashlib.sha256(exe.read_bytes()).hexdigest()==b['executable_sha256']
 c=next(c for c in json.loads(population.read_text())['cells'] if c['cell_id']=='lemvig_4204_3695')
 p=c['native_input_paths']; original=Path(p['phase.in']).read_text(); assert original.splitlines()[0]=='SWAP5_B2_SEASONAL_PHASE_V3'
 results={}
 def trial(name, phase, restart='-', success=False, stop=3600):
  target=out/name; target.mkdir(); packet=target/'phase.in'; packet.write_text(phase)
  argv=[str(exe),p['case.in'],p['forcing.in'],str(target),'900',str(restart),'arithmetic','rsl',str(packet),c['vegetation'],p['daily_weather.in'],str(stop),'budget','prepared','phase','source']
  r=subprocess.run(argv,capture_output=True,timeout=60)
  (target/'stdout.txt').write_bytes(r.stdout);(target/'stderr.txt').write_bytes(r.stderr)
  results[name]={'returncode':r.returncode,'argv':argv}
  assert (r.returncode==0)==success,(name,r.stderr[-600:])
  return target
 accepted=trial('actual-source-prefix',original,success=True)
 assert 'CHECKPOINTED_PREFIX' in (accepted/'run_status.txt').read_text()
 rows=original.splitlines()
 for name,bounds in [('invalid-cold','-51 50'),('invalid-order','0 50'),('nonfinite','NaN 50')]:
  trial(name,'\n'.join(rows[:-1]+[bounds])+'\n')
 trial('extra-word',original+'unexpected\n')
 # Both domains are valid, but the changed physical domain cannot consume this checkpoint.
 changed='\n'.join(rows[:-1]+['-49 50'])+'\n'
 trial('changed-domain-restart',changed,accepted/'final.b2state',stop=7200)
 results['qualification']='EXPERIMENTAL_NOT_QUALIFIED'
 results['scope']='Actual first-hour native integration plus malformed/stale-domain refusal; not complete regional trajectory'
 (out/'phase_packet_receipt.json').write_text(json.dumps(results,indent=2)+'\n')
 print(json.dumps({k:v['returncode'] for k,v in results.items() if isinstance(v,dict)}))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--build',type=Path,required=True);p.add_argument('--population',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();run(a.build,a.population,a.output)
