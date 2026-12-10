"""Prospective E52 boundary. Closed owners are never projected to this HEAD."""
import pathlib, subprocess
ROOT = pathlib.Path(__file__).resolve().parents[2]
BASE = '91a05dcf47b9b12301f066f0843cd722056e4cb1'
def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)
def tree(ref):
    return {n.decode(): h.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for h,n in [row.split(b'\t',1)]}
def check():
    assert not git('status','--porcelain=v1','--untracked-files=all')
    assert not git('for-each-ref','--format=%(refname)','refs/replace')
    git('merge-base','--is-ancestor',BASE,'HEAD')
    old,now=tree(BASE),tree('HEAD')
    for path,entry in old.items():
        assert now.get(path)==entry, ('Changed admitted dependency',path)
    added=sorted(set(now)-set(old))
    for path in added:
        assert path in ['src/process/mod_terminal_explicit_soil52.f90','.github/workflows/nomacro-energy52.yml'] or path.startswith(('tests/nomacro_energy52/','integration/nomacro-energy52/','app/soil_energy52/')),path
    return dict(actual_source=git('rev-parse','HEAD').decode().strip(),baseline=BASE,unchanged_entries=len(old),new_paths=added,old_closed_owners_executed=False,old_owner_HEAD_projected=False,excluded_pair_actual_selections=0)
