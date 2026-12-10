"""Prospective E50 source boundary; all actual admitted E49 bytes stay literal."""
import pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2]
BASE='87ae2ecb690497088b19fc9ff2b67ad4a9599ed4'
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def tree(ref):return{n.decode():h.decode()for r in git('ls-tree','-r','-z',ref).split(b'\0')if r for h,n in[r.split(b'\t',1)]}
def check():
 assert not git('status','--porcelain=v1','--untracked-files=all')and not git('for-each-ref','--format=%(refname)','refs/replace')
 git('merge-base','--is-ancestor',BASE,'HEAD');old,current=tree(BASE),tree('HEAD')
 for name,row in old.items():assert current.get(name)==row,('Changed admitted source/evidence',name)
 added=sorted(set(current)-set(old))
 for name in added:assert name in ['src/process/mod_persistent_phase_soil50.f90','.github/workflows/nomacro-energy50.yml']or name.startswith(('tests/nomacro_energy50/','app/soil_energy50/','integration/nomacro-energy50/')),('Unreviewed source addition',name)
 return dict(status='ACTUAL_ADMITTED_E49_LITERAL_NEW_PERSISTENT_PHASE_ONLY',actual_source=git('rev-parse','HEAD').decode().strip(),actual_tree=git('rev-parse','HEAD^{tree}').decode().strip(),baseline=BASE,old_entries=len(old),new_paths=added,old_closed_owners_executed=False,old_owner_HEAD_projected=False,compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
