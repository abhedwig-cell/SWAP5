"""Exact current source inverse; no old owner or physics at a projected HEAD."""
import argparse,hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='998d4593656ab21aa3c01c763932edd6bb30c40d'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def check(output):
    q=json.loads((ROOT/'integration/nomacro-energy16/SOURCE_INVERSES_V1.json').read_bytes())
    assert q['baseline']==BASE
    assert set(q['files'])=={'src/process/mod_pmdirect_swetr0_process.f90','src/process/mod_reference_et_demand_process.f90',
      'app/soil_energy08/original_project.py','app/soil_energy08/original_temperature.f90',
      'docs/status-a/CURRENT_STATUS.md','docs/status-a/CURRENT_ARCHITECTURE.md','docs/status-a/TRACEABILITY.md'}
    for path,pin in q['files'].items():
        original=git('cat-file','blob',BASE+':'+path);actual=git('cat-file','blob','HEAD:'+path)
        assert H(original)==pin['original_sha256'] and H(actual)==pin['target_sha256']
        assert (ROOT/path).read_bytes().replace(b'\r\n',b'\n')==actual
        restored=actual.decode().splitlines(keepends=True)
        for edit in reversed(pin['edits']):
            i,j=edit['new_start'],edit['new_end'];assert ''.join(restored[i:j])==edit['new'];restored[i:j]=edit['old'].splitlines(keepends=True)
        assert ''.join(restored).encode()==original
    for row in git('diff','--name-status','--no-renames',BASE,'HEAD').decode().splitlines():
        status,name=row.split('\t')
        if status=='M':assert name in q['files'],name
        else:assert status=='A' and (name.startswith(('tests/nomacro_energy16/','integration/nomacro-energy16/')) or name in
          {'.github/workflows/nomacro-energy16.yml','app/soil_energy08/original_surface16.f90'}),name
    result=dict(status='ACTUAL_DAILY_METEO_WATER_SOURCE_AND_DOC_INVERSE_ALL_OTHER_PREDECESSOR_BYTES_PASS',
      actual_head=git('rev-parse','HEAD').decode().strip(),baseline=BASE,
      original_B1_E08_E15_kernels_native_schemas_default_release_closed_owners_literal=True,
      compiler_executions=0,model_executions=0,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
    output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(result['status']);return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();check(a.output.resolve())
