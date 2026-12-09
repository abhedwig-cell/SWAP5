"""New predeclared scalar atmospheric controls only; no original model period."""
import argparse,json,pathlib,subprocess,hashlib,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
ORDER=['mode','cp','tmin','tmax','phase_known','phase_owner','liquid','ice','t','k','shortwave','longwave','seconds','albedo','emissivity','sigma','air_contact','air_t','forcing_known','optics_known','owner']
def run(bundle,output):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 output.mkdir(exist_ok=False);source=ROOT/'tests/nomacro_energy39/CASES_PROSPECTIVE.json';cases=json.loads(source.read_bytes());meta=json.loads((bundle/'BUILD.json').read_bytes());exe=bundle/('atmosphere39.exe' if sys.platform=='win32' else 'atmosphere39');assert H(exe.read_bytes())==meta['executable_sha256']
 for n,sha in meta['objects'].items():assert H((bundle/n).read_bytes())==sha
 body=str(len(cases['cases']))+'\n'+'\n'.join(' '.join(str(c['input'][k]) for k in ORDER) for c in cases['cases'])+'\n';(output/'REQUEST.txt').write_bytes(body.encode());(output/'SCENARIOS.json').write_bytes(source.read_bytes());q=subprocess.run([exe],cwd=output,input=body.encode(),capture_output=True,timeout=120);(output/'STDOUT.txt').write_bytes(q.stdout);(output/'STDERR.txt').write_bytes(q.stderr)
 result=dict(status='EXECUTED_INDEPENDENT_QUALIFICATION_PENDING' if q.returncode==0 else 'ACTUAL_EXECUTION_FAILURE_NO_QUALIFICATION',returncode=q.returncode,actual_build_source=meta['actual_source'],actual_execution_method_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),executable_sha256=meta['executable_sha256'],cases_sha256=H(source.read_bytes()),request_sha256=H(body.encode()),model_periods_executed=0,scalar_probe_ordinals_are_not_model_days=True,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0);(output/'EXECUTION.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));assert q.returncode==0,q.stderr.decode(errors='replace');return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--bundle',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();run(a.bundle,a.output)
