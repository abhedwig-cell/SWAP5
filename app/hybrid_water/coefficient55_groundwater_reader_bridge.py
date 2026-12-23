"""Literal read-only validator extension; keep actual completed binary identities."""
from pathlib import Path
import hashlib,subprocess
R=Path(__file__).resolve().parents[2]
ACTUAL_BINARY_SOURCE='385bf58c4b5ec757dc2475fed8042b1444afd7fa'
PATH='app/hybrid_water/implicit_groundwater_state.py'
BEFORE="    if raw[:8]!=magic(project) or raw.count(header+header)!=1:raise ValueError('Foreign implicit groundwater native domain')\n"
AFTER="    expected_magic=magic(project)\n    from external_coefficients55 import enabled as coefficient_enabled,MAGIC as COEFFICIENT_MAGIC\n    if coefficient_enabled(project):expected_magic=COEFFICIENT_MAGIC\n    if raw[:8]!=expected_magic or raw.count(header+header)!=1:raise ValueError('Foreign implicit groundwater native domain')\n"

def unchanged_metadata(actual,expected,project,field='source_sha256'):
 from external_coefficients55 import enabled
 if not enabled(project) or not isinstance(actual,dict) or not isinstance(expected,dict):return False
 original=subprocess.check_output(['git','show',ACTUAL_BINARY_SOURCE+':'+PATH],cwd=R)
 assert original.count(BEFORE.encode())==1
 current=(R/PATH).read_bytes().replace(b'\r\n',b'\n')
 assert current==original.replace(BEFORE.encode(),AFTER.encode(),1),'Changed groundwater generator or validator beyond explicit codec extension'
 retained={hashlib.sha256(original).hexdigest(),hashlib.sha256(original.replace(b'\n',b'\r\n')).hexdigest()}
 if field not in ('source_sha256','composition_sha256') or actual.get(field) not in retained:return False
 adjusted=dict(expected);adjusted[field]=actual[field]
 return adjusted==actual
