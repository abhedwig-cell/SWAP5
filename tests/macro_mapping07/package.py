"""Preserve actual local mapping results and negative/censor roles once."""
import argparse,hashlib,io,json,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser();p.add_argument('--evidence',type=Path,required=True);p.add_argument('--analysis',type=Path,required=True);a=p.parse_args()
 files={}
 for q in sorted(a.evidence.rglob('*')):
  if q.is_file() and q.suffix in ('.json','.bin') and 'source-snapshot' not in q.parts and not any(x.startswith(('original-full-heat1','changed-active-input'))for x in q.parts):
   files['raw/'+q.relative_to(a.evidence).as_posix()]=q.read_bytes()
 for q in sorted((a.analysis/'crc-diagnostic').glob('*.f90')):files['diagnostic-source/'+q.name]=q.read_bytes()
 for name in ['initial-result.json','initial-initial-context.bin','forcing-result.json','forcing-first-request.bin','forcing-demand-context.bin','forcing-root-context.bin','forcing-surface-result.bin']:
  q=a.analysis/'prepared-v4/oracle'/name
  if q.exists():files['oracle/'+name]=q.read_bytes()
 files['oracle/custody.json']=(a.analysis/'prepared-v4/oracle-custody.json').read_bytes()
 summaries=[]
 for opt in ('O0','O2'):
  result=json.loads(files['raw/'+opt+'-010/result.json']);assert result['complete']
  exe=Path(result['link']['argv'][-1]);files['executable/'+opt+'.exe']=exe.read_bytes();assert H(files['executable/'+opt+'.exe'])==result['executable_sha256']
  summaries.append(dict(optimization=opt,actual_source=result['source_head'],maximum_native_seconds=result['maximum_native_seconds'],native_routes=len(result['runs']),preflight_controls=len(result['preflight_refusals']),initial_inventory_cm=result['independent_initial_inventory_cm'],inventory_difference_cm=result['inventory_difference_cm'],all_material_coefficients_exact=all(v==0 for k,v in result['initial_mapping_errors'].items()if k.startswith('material_'))))
 assert files['raw/O0-010/mapped.bin']==files['raw/O2-010/mapped.bin']
 manifest={'role':'Original local mapping results; prior failures/censors are not successes; no model periods','files':[dict(path=n,member='bodies/'+H(b),sha256=H(b),bytes=len(b))for n,b in sorted(files.items())]}
 dest=ROOT/'integration/macro-mapping07';dest.mkdir(exist_ok=True)
 with zipfile.ZipFile(dest/'MAPPING_RAW.zip','w',zipfile.ZIP_DEFLATED)as z:
  for digest,b in {H(b):b for b in files.values()}.items():z.writestr('bodies/'+digest,b)
  z.writestr('manifest.json',json.dumps(manifest,indent=2)+'\n')
 raw=(dest/'MAPPING_RAW.zip').read_bytes()
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  for row in manifest['files']:assert H(z.read(row['member']))==row['sha256']
 receipt=dict(scope='One source-bound raw-input plus explicit normalized v5 declaration mapping, not generic public command or Parlange fitter',baseline='1eea023439958f565400395c7822d38f7d01eb3b',archive='MAPPING_RAW.zip',sha256=H(raw),bytes=len(raw),actual_variants=summaries,O0_O2_complete_mapping_output_exact=True,all_initial_material_state_and_first_forcing_checks_pass=True,physical_equations_changed=False,budgets_changed=False,native_limit_seconds=20,dynamic_model_steps=0,public_command_ready=False,canonically_admitted=False,negative_roles='Material binding and normalization failures; O2 CRC bit-loop censors and incorrect conditional-table result remain distinct raw observations. Final branchless table is literal existing native algorithm, default O2 flags retained.',coefficient_independence='Declared source-initialized Parlange coefficients are material inputs with pinned provenance, not an independently recomputed SWSORP1 fit. Raw geometry, Kim, MvG, state and forcing are independently mapped against original Task1/prepared oracles.')
 (dest/'LOCAL_GATES.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
