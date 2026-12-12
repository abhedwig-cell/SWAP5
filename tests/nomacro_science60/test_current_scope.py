"""Actual source drift controls: numerical body, query, dispatch and foreign code."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science60.current_scope import check,tree,blob,validate
check();current=tree('HEAD')
def refuses(entries,read):
 try:validate(entries,read)
 except AssertionError:return
 raise AssertionError('Changed admitted numerical body/query/dispatch accepted')
bad=dict(current);bad['src/process/mod_closed_soil_freezing57.f90']='100644 blob '+'0'*40;refuses(bad,lambda n:blob('HEAD',n))
bad=dict(current);bad['src/process/unknown_extra_module.f90']='100644 blob '+'0'*40;refuses(bad,lambda n:blob('HEAD',n))
for path in ('src/process/mod_phase_energy13.f90','src/process/mod_atmosphere_phase_soil39.f90','.github/workflows/fci-canonical.yml'):
 refuses(current,lambda n:blob('HEAD',n)+(b'\nUNDECLARED_BODY_CHANGE\n'if n==path else b''))
print('CURRENT60_SOURCE_BASELINE_QUERY_DISPATCH_AND_FIVE_REAL_DRIFT_REFUSALS_PASS')
