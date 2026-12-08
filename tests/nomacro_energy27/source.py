"""Whole admitted predecessor preservation with two exact dispatch insertions."""
import hashlib,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];BASE='377eee4e0d5f20a520f8775046a74d58aa164b5a';H=lambda b:hashlib.sha256(b).hexdigest()
FCI='.github/workflows/fci-canonical.yml';PUB='tests/nomacro_drainage/frost_publication_scope.py'
HOOK='''if [[ -f tests/nomacro_energy27/verify.py ]]; then
            mkdir -p "$RUNNER_TEMP/modular-feedback"
            python3 -B tests/nomacro_energy27/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-energy27.json"
          el'''
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-energy27.json\n'
PUBHOOK='''    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy27/verify.py').exists():
        import importlib.util
        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy27/verify.py'
        spec=importlib.util.spec_from_file_location('energy27_current_scope',path)
        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)
        return owner.publication_dependencies_unchanged()
'''
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def tree(ref):return {name:header for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for header,name in [row.split(b'\t',1)]}
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace');git('merge-base','--is-ancestor',BASE,'HEAD');old,current=tree(BASE),tree('HEAD')
 for name,row in old.items():
  p=name.decode()
  if p==FCI:
   b=blob('HEAD',p).decode();assert b.count(HOOK)==b.count(ARTIFACT)==1 and b.replace(HOOK,'',1).replace(ARTIFACT,'',1)==blob(BASE,p).decode()
  elif p==PUB:
   b=blob('HEAD',p).decode();assert b.count(PUBHOOK)==1 and b.replace(PUBHOOK,'',1)==blob(BASE,p).decode()
  else:assert current.get(name)==row,('Undeclared admitted predecessor change',p)
 for name in set(current)-set(old):
  p=name.decode();assert p.startswith(('tests/nomacro_energy27/','integration/nomacro-energy27/')) or p in ('src/process/mod_soil_snow_energy27.f90','.github/workflows/nomacro-energy27.yml'),p
 return dict(status='WHOLE_ACTUAL_E26_CANONICAL_PREDECESSOR_LITERAL_EXCEPT_TWO_EXACT_NEW_DISPATCH_INSERTIONS',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),all_previously_admitted_SRC_app_original_archive_and_default_release_literal=True,all_closed_science_and_owner_bodies_literal=True,old_owner_replayed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0)
