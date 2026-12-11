"""Meaningful source admission negatives: old physics, dispatch and actual proof drift."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science66.current_scope import check,tree,blob,validate
check();current=tree('HEAD');count=0
def refuses(entries,read):
 global count
 try:validate(entries,read)
 except AssertionError:count+=1;return
 raise AssertionError('Changed qualified/admitted source accepted')
for path in ['src/legacy/b1_10_port/headcalc.f90','src/process/mod_surface_gas_energy63.f90','tests/nomacro_science65/verify.py']:
 bad=dict(current);bad[path]='100644 blob '+'0'*40;refuses(bad,lambda p:blob('HEAD',p))
contract=json.loads(blob('HEAD','tests/nomacro_science66/CURRENT_SOURCE_CONTRACT_V1.json'))
for path,rows in contract['shared_inverse_insertions'].items():
 body=blob('HEAD',path).replace(rows[0].encode(),b'',1)
 oid=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest();bad=dict(current);bad[path]=current[path].rsplit(' ',1)[0]+' '+oid
 refuses(bad,lambda p:body if p==path else blob('HEAD',p))
for path in ['src/process/mod_joint_water_energy66.f90','src/adapter/mod_reference_water_energy_observer66.f90','src/process/mod_water_energy_observation66.f90','tests/nomacro_science66/read_joint.py','tests/nomacro_science66/read_native_http.py']:
 body=blob('HEAD',path)+b'\nUNDECLARED_ACTUAL_MODEL_OR_READER_DRIFT\n';oid=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest();bad=dict(current);bad[path]='100644 blob '+oid
 refuses(bad,lambda p:body if p==path else blob('HEAD',p))
bad=dict(current);bad['app/undeclared_activation66.py']='100644 blob '+'0'*40;refuses(bad,lambda p:blob('HEAD',p))
assert count==13
print('CURRENT66_ADMITTED_SOURCE_FOUR_HOOKS_NUMERICAL_ENTRY_ACTUAL_MODEL_AND_THIRTEEN_DRIFT_REFUSALS_PASS')
