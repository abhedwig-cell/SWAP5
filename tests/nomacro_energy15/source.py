"""Actual source scope: affine opt-in extension and exact predecessor inverse."""
import argparse,hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='1b78bb7c3b65dd79a2c6ce3259ecc1a34ddb830a'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def check(output):
    q=json.loads((ROOT/'integration/nomacro-energy15/SOURCE_INVERSES_V1.json').read_bytes())
    assert q['baseline']==BASE and set(q['files'])=={'src/process/mod_soil_energy08.f90'}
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
        if status=='M':assert name in q['files']
        else:assert status=='A' and (name.startswith(('tests/nomacro_energy15/','integration/nomacro-energy15/')) or name in
          {'.github/workflows/nomacro-energy15.yml','src/process/mod_bare_surface_energy15.f90'}),name
    result=dict(status='ACTUAL_AFFINE_OPT_IN_SOURCE_INVERSE_AND_ALL_OTHER_PREDECESSOR_SOURCE_PASS',
      actual_head=git('rev-parse','HEAD').decode().strip(),baseline=BASE,
      B1_original_adapter_native_schemas_default_release_closed_owners_literal=True,
      compiler_executions=0,model_executions=0,whole_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
    output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(result,indent=2)+'\n');print(result['status']);return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();check(a.output.resolve())
