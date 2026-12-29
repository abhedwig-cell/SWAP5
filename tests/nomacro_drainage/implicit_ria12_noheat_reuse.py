"""Prove the exact read-only guard addition; retain genuine binary producer identity."""
from pathlib import Path
import subprocess
R=Path(__file__).resolve().parents[2]
PATH='app/hybrid_water/ordinary_pond_source_guard.py'
BLOCK=(b"    # NoHeat daily RIA CDE carries private output state with the water trial.\n"
       b"    from implicit_ria12_noheat_state import selected as noheat_ria12_selected\n"
       b"    if project.solute and noheat_ria12_selected(project) is not None:\n"
       b"        form='water'\n")
def verify(producer,current):
 git=lambda *a:subprocess.check_output(['git',*a],cwd=R)
 changed=git('diff','--name-only',producer,current,'--','app','src','tools','reference').decode().splitlines()
 if not changed:return dict(actual_producer=producer,actual_observer=current,whole_production_source_unchanged=True)
 assert changed==[PATH],changed
 old=git('show',producer+':'+PATH);new=git('show',current+':'+PATH)
 assert new.count(BLOCK)==1 and new.replace(BLOCK,b'',1)==old,'Foreign complete read-only source guard'
 return dict(actual_producer=producer,actual_observer=current,only_actual_production_change=PATH,literal_guard_inverse_exact=True,numerical_emitter_native_provider_and_flags_unchanged=True,old_BUILD_or_source_identity_rewritten=False)
