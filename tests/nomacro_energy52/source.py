"""Prospective E52 boundary. Closed owners are never projected to this HEAD."""
import pathlib, subprocess
ROOT = pathlib.Path(__file__).resolve().parents[2]
BASE = '91a05dcf47b9b12301f066f0843cd722056e4cb1'
def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)
def tree(ref):
    return {n.decode(): h.decode() for row in git('ls-tree','-r','-z',ref).split(b'\0') if row for h,n in [row.split(b'\t',1)]}
def check():
    from tests.nomacro_energy52.current_scope import check as current_check
    summary=current_check()
    return {**summary,'actual_source':summary['actual_head'],'unchanged_entries':summary['old_entries']-3}
