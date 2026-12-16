"""Preserve every old canonical entry; no closed owner executed at new HEAD."""
import json,pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2]
BASE='9e086202d161e1d19e752a9b65b77d03927e6415'
FCI='.github/workflows/fci-canonical.yml';PUB='tests/nomacro_drainage/frost_publication_scope.py'
HOOK='''if [[ -f tests/nomacro_energy40/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/nomacro_energy40/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-energy40.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-energy40.json\n'
PUBHOOK='''    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy40/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy40/verify.py'
        spec=importlib.util.spec_from_file_location('energy39_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return {name:header for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace')
 old,current=tree(BASE),tree('HEAD')
 for p,entry in old.items():
  name=p.decode()
  if name==FCI:
   text=git('cat-file','blob','HEAD:'+name).decode()
   if text!=git('cat-file','blob',BASE+':'+name).decode():
    assert text.count(HOOK)==text.count(ARTIFACT)==1 and text.replace(HOOK,'',1).replace(ARTIFACT,'',1)==git('cat-file','blob',BASE+':'+name).decode()
  elif name==PUB:
   text=git('cat-file','blob','HEAD:'+name).decode()
   if text!=git('cat-file','blob',BASE+':'+name).decode():
    assert text.count(PUBHOOK)==1 and text.replace(PUBHOOK,'',1)==git('cat-file','blob',BASE+':'+name).decode()
  else:assert current.get(p)==entry,('Old canonical entry changed',p)
 added=[]
 for p in set(current)-set(old):
  name=p.decode();assert name.startswith(('tests/nomacro_energy40/','integration/nomacro-energy40/','app/soil_energy40/')) or name in ('src/process/mod_atmosphere_phase_soil39.f90','.github/workflows/nomacro-energy40.yml','.github/workflows/nomacro-energy40-continuation.yml'),name
  added.append(name)
 return dict(status='WHOLE_CANONICAL_PREDECESSOR_LITERAL_EXCEPT_TWO_EXACT_OPEN_PHASE_APPLICATION_OWNER_DISPATCH_INSERTIONS',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),old_entries_preserved=len(old),new_paths=sorted(added),old_owners_replayed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0,historical_scientific_equivalence='NOT_QUALIFIED')
if __name__=='__main__':print(json.dumps(check()))
