"""Exact prospective coupling surface; closed E26 remains at its actual source."""
import argparse,hashlib,json,pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2]
BASE='377eee4e0d5f20a520f8775046a74d58aa164b5a'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def verify():
    assert not git('status','--porcelain=v1','--untracked-files=all')
    head=git('rev-parse','HEAD').decode().strip()
    names=git('diff','--name-only',BASE,head).decode().splitlines()
    allowed=lambda p:p.startswith(('tests/nomacro_energy27/','integration/nomacro-energy27/')) or p in (
        'src/process/mod_soil_snow_energy27.f90','.github/workflows/nomacro-energy27.yml')
    assert names and all(map(allowed,names)),names
    prefix='integration/nomacro-energy26/'
    receipt=json.loads(git('cat-file','blob',BASE+':'+prefix+'CANONICAL_ADMISSION_RECEIPT.json'))
    status=json.loads(git('cat-file','blob',BASE+':'+prefix+'STATUS.json'))
    assert status['qualified'] and status['canonical_admitted'] and receipt['canonical_admitted']
    assert status['code_M']=='e9655048515ccbd2f1cff6ad113524adbb868ac3'
    assert not status['whole_SWAP_energy_qualified'] and status['excluded_pair_actual_selections']==0
    for path in names:
        live=(ROOT/path).read_bytes().replace(b'\r\n',b'\n')
        assert live==git('cat-file','blob',head+':'+path),path
    return dict(status='PROSPECTIVE_COUPLING_ONLY_WHOLE_PREDECESSOR_LITERAL_SOURCE_PASS',actual_head=head,
        actual_tree=git('rev-parse',head+'^{tree}').decode().strip(),baseline=BASE,
        changed_paths=names,changed_git_sha256={p:H(git('cat-file','blob',head+':'+p)) for p in names},
        closed_E26_code=status['code_M'],closed_E26_science=status['science_source'],
        old_scientific_owners_replayed=False,old_source_or_compiled_identities_relabelled=False,
        compiler_executions=0,model_executions=0,canonical_admitted=False,
        whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',
        excluded_pair_actual_selections=0)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args()
    r=verify();a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ('changed_paths','changed_git_sha256')}))
