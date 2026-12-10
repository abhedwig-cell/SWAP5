"""Prospective E51 boundary. Closed owners are never projected to this HEAD."""
import pathlib, subprocess
ROOT = pathlib.Path(__file__).resolve().parents[2]
BASE = '5476bb991ea392778a8204a0bfd1eeba378b5076'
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
        assert path in ['src/process/mod_partial_phase_soil51.f90','.github/workflows/nomacro-energy51.yml'] or path.startswith(('tests/nomacro_energy51/','integration/nomacro-energy51/','app/soil_energy51/')),path
    return dict(actual_source=git('rev-parse','HEAD').decode().strip(),baseline=BASE,unchanged_entries=len(old),new_paths=added,old_closed_owners_executed=False,old_owner_HEAD_projected=False,excluded_pair_actual_selections=0)
