"""Discriminate source/dependency drift at the actual current boundary, no model."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science58.current_scope import check,tree,blob,validate
scope=check();current=tree('HEAD')
def refuses(entries,read):
    try:validate(entries,read)
    except AssertionError:return
    raise AssertionError('Changed old/foreign source accepted')
bad=dict(current);bad['src/process/mod_phase_energy13.f90']='100644 blob '+'0'*40;refuses(bad,lambda n:blob('HEAD',n))
bad=dict(current);bad['src/process/unknown_extra_module.f90']='100644 blob '+'0'*40;refuses(bad,lambda n:blob('HEAD',n))
refuses(current,lambda n:blob('HEAD',n)+b'\nUNDECLARED_SHARED_ADMISSION_CHANGE\n')
print('CURRENT58_SOURCE_BASELINE_AND_THREE_REAL_DRIFT_REFUSALS_PASS')
