"""Source/admission negatives for this material conservative equation correction."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science67.current_scope import check,tree,blob,validate
check();current=tree('HEAD');count=0
def refuses(entries,read):
 global count
 try:validate(entries,read)
 except AssertionError:count+=1;return
 raise AssertionError('Changed qualified/admitted source accepted')
for path in ['src/legacy/b1_10_port/headcalc.f90','src/process/mod_surface_gas_energy63.f90','tests/nomacro_science66/verify.py']:
 bad=dict(current);bad[path]='100644 blob '+'0'*40;refuses(bad,lambda p:blob('HEAD',p))
contract=json.loads(blob('HEAD','tests/nomacro_science67/CURRENT_SOURCE_CONTRACT_V1.json'))
for path,rows in contract['shared_inverse_insertions'].items():
 body=blob('HEAD',path).replace(rows[0].encode(),b'',1);oid=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest();bad=dict(current);bad[path]=current[path].rsplit(' ',1)[0]+' '+oid
 refuses(bad,lambda p:body if p==path else blob('HEAD',p))
for path in ['tests/nomacro_science67/read_joint.py','tests/nomacro_science67/read_native_http.py','tests/nomacro_science67/read_ports67.py','tests/nomacro_science67/source_inverse.py','tests/nomacro_science67/water_ports67.f90']:
 body=blob('HEAD',path)+b'\nUNDECLARED_ACTUAL_MODEL_OR_READER_DRIFT\n';oid=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest();bad=dict(current);bad[path]='100644 blob '+oid
 refuses(bad,lambda p:body if p==path else blob('HEAD',p))
path='src/legacy/b1_10_port/headcalc.f90';body=blob('HEAD',path).replace(b'NN == 1 .and.',b'NN <= 2 .and.',1);oid=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest();bad=dict(current);bad[path]='100644 blob '+oid;refuses(bad,lambda p:body if p==path else blob('HEAD',p))
bad=dict(current);bad['app/undeclared_activation67.py']='100644 blob '+'0'*40;refuses(bad,lambda p:blob('HEAD',p))
assert count==14
print('CURRENT67_ADMITTED_SOURCE_FOUR_HOOKS_NARROW_PREDICATE_AND_FOURTEEN_DRIFT_REFUSALS_PASS')
