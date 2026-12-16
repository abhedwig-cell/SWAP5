"""Exact thermal transaction source inverse and entire predecessor preservation."""
import argparse,hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def check(output):
    q=json.loads((ROOT/'integration/nomacro-energy14/SOURCE_INVERSES_V1.json').read_text())
    assert q['baseline']=='fba8b98a8e087e61bacd9a4a8609f323e37b7367'
    assert set(q['files'])=={'app/soil_energy08/original_temperature.f90'}
    for path,pin in q['files'].items():
        original=git('cat-file','blob',q['baseline']+':'+path);actual=git('cat-file','blob','HEAD:'+path)
        assert H(original)==pin['original_sha256'] and H(actual)==pin['target_sha256']
        assert (ROOT/path).read_bytes().replace(b'\r\n',b'\n')==actual
        restored=actual.decode().splitlines(keepends=True)
        for edit in reversed(pin['edits']):
            i,j=edit['new_start'],edit['new_end'];assert ''.join(restored[i:j])==edit['new'];restored[i:j]=edit['old'].splitlines(keepends=True)
        assert ''.join(restored).encode()==original
    for row in git('diff','--name-status','--no-renames',q['baseline'],'HEAD').decode().splitlines():
        status,name=row.split('\t')
        if status=='M':assert name in q['files']
        else:assert status=='A' and (name.startswith(('tests/nomacro_energy14/','integration/nomacro-energy14/')) or name=='.github/workflows/nomacro-energy14.yml')
    result=dict(status='EXACT_THERMAL_TRANSACTION_INVERSE_AND_ALL_OTHER_PREDECESSOR_SOURCE_PASS',actual_source=git('rev-parse','HEAD').decode().strip(),baseline=q['baseline'],B1_all_energy_kernels_other_apps_and_native_schemas_literal=True,compiler_executions=0,model_executions=0,whole_scientific_equivalence='NOT_QUALIFIED',excluded_tillage_bottom9_model_and_negative_selections=0)
    output.write_text(json.dumps(result,indent=2)+'\n');print(result['status']);return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();check(a.output)
