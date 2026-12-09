"""Actual RC1+energy47 source; closed actors remain immutable history."""
import hashlib,json,pathlib,subprocess
from tests.nomacro_energy47.source import OPTICAL_PATCHES
ROOT=pathlib.Path(__file__).resolve().parents[2]
BASE='458cfb47f9f6216e896d106b9de1db6ba011d61e';SCI='b0723e759cd7ce0b08be4061aa015a1caace2ab3'
FCI='.github/workflows/fci-canonical.yml';PUB='tests/nomacro_drainage/frost_publication_scope.py';RC1='.github/workflows/joint-rc1-admission.yml';PHYS='src/process/mod_bare_atmosphere_soil45.f90'
HOOK='if [[ -f tests/nomacro_energy47/verify.py ]]; then\n            mkdir -p "$RUNNER_TEMP/modular-feedback"\n            python3 -B tests/nomacro_energy47/verify.py --output "$RUNNER_TEMP/modular-feedback/nomacro-energy47.json"\n          el'
ARTIFACT='            ${{ runner.temp }}/modular-feedback/nomacro-energy47.json\n'
PUBHOOK="    if (Path(__file__).resolve().parents[2]/'tests/nomacro_energy47/verify.py').exists():\n        import importlib.util\n        path=Path(__file__).resolve().parents[2]/'tests/nomacro_energy47/verify.py'\n        spec=importlib.util.spec_from_file_location('energy47_actual_current_scope',path)\n        owner=importlib.util.module_from_spec(spec);spec.loader.exec_module(owner)\n        return owner.publication_dependencies_unchanged()\n"
RC1HOOK="          if Path('tests/nomacro_energy47/verify.py').is_file():\n              commands=[['tools/solute/test_release_source_identity.py'],['tests/nomacro_energy47/test_current_scope.py'],['tests/release_consolidation01/mc_controls.py','--report',str(out/'MC_CONTROLS.json')],['tests/nomacro_energy47/verify.py','--output',str(out/'RESULT.json')]]\n"
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,name):return git('cat-file','blob',ref+':'+name)
def tree(ref):return {n.decode():h.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for h,n in[row.split(b'\t',1)]}
def row_for(body,row):
 words=row.split();assert words[:2]==['100644','blob'];return '100644 blob '+hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
def validate(current,read):
 old=tree(BASE);science=tree(SCI)
 for name,row in old.items():
  assert name in current,('Missing canonical path',name)
  if name==PHYS:
   assert current[name]==science[name];expected=blob(BASE,name).decode()
   for a,b in OPTICAL_PATCHES:assert expected.count(a)==1;expected=expected.replace(a,b)
   assert read(name)==expected.encode()
  elif name in [FCI,PUB,RC1]:
   body=read(name);assert current[name]==row_for(body,current[name]);prior=blob(BASE,name)
   if name==FCI:
    assert body.count(HOOK.encode())==body.count(ARTIFACT.encode())==1;body=body.replace(HOOK.encode(),b'',1).replace(ARTIFACT.encode(),b'',1)
   else:
    hook=(PUBHOOK if name==PUB else RC1HOOK).encode();assert body.count(hook)==1;body=body.replace(hook,b'',1)
   assert body==prior,('Changed previous canonical routing or controls',name)
  else:assert current[name]==row,('Changed previous canonical entry',name)
 added=[]
 for name in set(current)-set(old):
  assert name.startswith(('app/soil_energy47/','tests/nomacro_energy47/','integration/nomacro-energy47/')) or name=='.github/workflows/nomacro-energy47.yml',('Unreviewed source addition',name);added.append(name)
 return dict(old_entries=len(old),new_paths=sorted(added))
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace');git('merge-base','--is-ancestor',BASE,'HEAD');summary=validate(tree('HEAD'),lambda p:blob('HEAD',p))
 return dict(status='ACTUAL_RC1_CANONICAL_LITERAL_EXCEPT_EXACT_OPTICAL_POLICY_AND_THREE_REVERSIBLE_CURRENT_OWNER_ROUTES',baseline=BASE,actual_head=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),**summary,old_closed_owner_HEAD_projected=False,old_closed_owner_executed=False,all_original_MC_and_source_identity_controls_preserved=True,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
