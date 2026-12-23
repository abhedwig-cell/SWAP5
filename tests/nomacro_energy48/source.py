"""Preserve actual admitted E47; only the declared terminal-interface capability."""
import pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2]
BASE='16ed515296423aa91e2efc11a2f36cdda643c7e0'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return{n.decode():h.decode() for r in git('ls-tree','-r','-z',ref).split(b'\0') if r for h,n in[r.split(b'\t',1)]}
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all') and not git('for-each-ref','--format=%(refname)','refs/replace');git('merge-base','--is-ancestor',BASE,'HEAD');old,current=tree(BASE),tree('HEAD')
 for name,row in old.items():assert current.get(name)==row,('Changed admitted source or evidence',name)
 added=sorted(set(current)-set(old))
 for name in added:assert name in ['src/process/mod_terminal_phase_surface48.f90','.github/workflows/nomacro-energy48.yml'] or name.startswith(('tests/nomacro_energy48/','app/soil_energy48/','integration/nomacro-energy48/')),('Unreviewed capability path',name)
 return dict(status='ACTUAL_ADMITTED_E47_LITERAL_NEW_TERMINAL_INTERFACE_CAPABILITY_ONLY',actual_source=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,old_entries=len(old),new_paths=added,closed_owner_executed=False,old_owner_HEAD_projected=False,model_calls=0,compiler_calls=0,qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
