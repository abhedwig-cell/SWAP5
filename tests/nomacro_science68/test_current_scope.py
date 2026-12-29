"""Refuse source, registration, oracle and admission-dispatch drift."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science68.current_scope import check,tree,blob,validate
check();current=tree('HEAD');count=0
def refuses(entries,read):
 global count
 try:validate(entries,read)
 except AssertionError:count+=1;return
 raise AssertionError('Changed qualified production, oracle or registration source accepted')
for path in ['src/legacy/b1_10_port/headcalc.f90','src/process/mod_surface_gas_energy63.f90','tests/nomacro_science67/verify.py']:
 bad=dict(current);bad[path]='100644 blob '+'0'*40;refuses(bad,lambda p:blob('HEAD',p))
contract=json.loads(blob('HEAD','tests/nomacro_science68/CURRENT_SOURCE_CONTRACT_V1.json'))
for path,rows in contract['shared_inverse_insertions'].items():
 body=blob('HEAD',path).replace(rows[0].encode(),b'',1);oid=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest();bad=dict(current);bad[path]=current[path].rsplit(' ',1)[0]+' '+oid;refuses(bad,lambda p:body if p==path else blob('HEAD',p))
for path in ['tests/nomacro_science68/fsi35_preservation.py','tests/nomacro_science68/read_native.py','tests/nomacro_science68/build_native.py','integration/nomacro-science68/FSI35_SOURCE_SUCCESSOR_V1.json','tests/fci/run_fci93_non_m1_fixed_k_qualification.sh']:
 body=blob('HEAD',path)+b'\nUNDECLARED_ORACLE_OR_REGISTRATION_DRIFT\n';oid=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest();bad=dict(current);bad[path]='100644 blob '+oid;refuses(bad,lambda p:body if p==path else blob('HEAD',p))
bad=dict(current);bad['src/undeclared_activation68.f90']='100644 blob '+'0'*40;refuses(bad,lambda p:blob('HEAD',p))
assert count==15
print('CURRENT68_ALL_PRODUCTION_LITERAL_SIX_DISPATCHES_ORIGINAL_NATIVE_ORACLES_AND_FIFTEEN_DRIFT_REFUSALS_PASS')
