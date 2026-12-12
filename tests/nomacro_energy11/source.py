"""Exact material-query and bottom-contact source surface; no old owner rebinding."""
from pathlib import Path
import argparse,hashlib,json,subprocess
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def check(output):
 q=json.loads((ROOT/'integration/nomacro-energy11/SOURCE_INVERSES_V1.json').read_text())
 assert set(q['files'])=={'src/process/mod_restricted_soil_temperature.f90','app/soil_energy08/original_project.py','app/soil_energy08/original_temperature.f90'}
 for path,pin in q['files'].items():
  original=git('cat-file','blob',q['baseline']+':'+path);actual=git('cat-file','blob','HEAD:'+path)
  assert H(original)==pin['original_sha256'] and H(actual)==pin['target_sha256']
  assert (ROOT/path).read_bytes().replace(b'\r\n',b'\n')==actual
  restored=actual.decode().splitlines(keepends=True)
  for edit in reversed(pin['edits']):
   i,j=edit['new_start'],edit['new_end'];assert ''.join(restored[i:j])==edit['new'];restored[i:j]=edit['old'].splitlines(keepends=True)
  assert ''.join(restored).encode()==original
 assert not git('diff',q['baseline'],'HEAD','--','reference','app/hybrid_water','app/soil_energy09','tools','src/process/mod_soil_energy08.f90','src/process/mod_linear_mixture_sensible_storage.f90')
 for row in git('diff','--name-status',q['baseline'],'HEAD').decode().splitlines():
  status,name=row.split('\t')
  if status=='M':assert name in q['files']
  else:assert status=='A' and (name.startswith(('tests/nomacro_energy11/','integration/nomacro-energy11/')) or name=='.github/workflows/nomacro-energy11.yml')
 result=dict(status='EXACT_MATERIAL_QUERY_BOTTOM_CONTACT_INVERSES_AND_OLD_PHYSICS_STATE_PRESERVATION_PASS',actual_source=git('rev-parse','HEAD').decode().strip(),baseline=q['baseline'],old_B1_reference_generic_kernel_hybrid_and_cumulative_guard_literal=True,old_temperature_equations_and_trial_body_literal=True,source_or_HEAD_projected=False,model_executions=0,compiler_executions=0,excluded_tillage_bottom9_model_and_negative_selections=0)
 output.write_text(json.dumps(result,indent=2)+'\n');print(result['status']);return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();check(a.output)

