"""Preserve actual admitted E48; admit only the declared new internal receiver."""
import pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2];BASE='7bb388648b9f44b33da4c938d23cc712e7bf02b8'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return{n.decode():h.decode()for r in git('ls-tree','-r','-z',ref).split(b'\0')if r for h,n in[r.split(b'\t',1)]}
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all')and not git('for-each-ref','--format=%(refname)','refs/replace');git('merge-base','--is-ancestor',BASE,'HEAD');old,current=tree(BASE),tree('HEAD')
 for name,row in old.items():assert current.get(name)==row,('Changed admitted source or evidence',name)
 added=sorted(set(current)-set(old))
 for name in added:assert name in['src/process/mod_terminal_liquid_soil49.f90','.github/workflows/nomacro-energy49.yml']or name.startswith(('tests/nomacro_energy49/','app/soil_energy49/','integration/nomacro-energy49/')),('Unreviewed capability path',name)
 return dict(status='ACTUAL_ADMITTED_E48_LITERAL_NEW_INTERNAL_LIQUID_SOIL_CAPABILITY_ONLY',actual_source=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,old_entries=len(old),new_paths=added,closed_owner_executed=False,old_owner_HEAD_projected=False,model_calls=0,compiler_calls=0,qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
