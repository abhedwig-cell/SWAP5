"""Whole predecessor source preservation, without replaying a closed owner."""
import argparse,hashlib,json,pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2];BASE='a1b92baadcd1df91963de3ce7c1afd7aa0061ab0'
H=lambda b:hashlib.sha256(b).hexdigest()
FCI='.github/workflows/fci-canonical.yml';PUB='tests/nomacro_drainage/frost_publication_scope.py'
HOOK='''if [[ -f tests/nomacro_energy28/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/nomacro_energy28/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-energy28.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-energy28.json\n'
PUBHOOK='''    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy28/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy28/verify.py'
        spec=importlib.util.spec_from_file_location('energy28_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {name:header for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
def check():
    assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
    old,current=tree(BASE),tree('HEAD')
    for path,entry in old.items():
        name=path.decode()
        if name==FCI:
            b=git('cat-file','blob','HEAD:'+name).decode()
            assert b.count(HOOK)==b.count(ARTIFACT)==1 and b.replace(HOOK,'',1).replace(ARTIFACT,'',1)==git('cat-file','blob',BASE+':'+name).decode()
        elif name==PUB:
            b=git('cat-file','blob','HEAD:'+name).decode()
            assert b.count(PUBHOOK)==1 and b.replace(PUBHOOK,'',1)==git('cat-file','blob',BASE+':'+name).decode()
        else:assert current.get(path)==entry,('Undeclared old source change',name)
    added=[]
    for path in set(current)-set(old):
        name=path.decode();assert name.startswith(('app/soil_energy28/','tests/nomacro_energy28/','integration/nomacro-energy28/')) or name=='.github/workflows/nomacro-energy28.yml',name
        added.append(name)
    return dict(status='WHOLE_CANONICAL_PREDECESSOR_LITERAL_EXCEPT_TWO_EXACT_NEW_G0_OWNER_DISPATCH_INSERTIONS',baseline=BASE,
      actual_head=git('rev-parse','HEAD').decode().strip(),new_paths=sorted(added),old_source_and_science_and_owner_bodies_literal=True,
      old_owner_HEAD_projected=False,old_owner_replayed=False,source_only=True,compiler_executions=0,model_executions=0,
      historical_scientific_equivalence='NOT_QUALIFIED',whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();r=check();a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
