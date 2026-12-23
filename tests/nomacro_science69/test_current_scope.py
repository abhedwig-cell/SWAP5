"""Reject drift in source, the opt-in boundary, proof readers and admission dispatch."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science69.current_scope import check,tree,blob,validate,MODEL,oid
check();current=tree('HEAD');count=0
def refuses(entries,read):
    global count
    try:validate(entries,read)
    except AssertionError:count+=1;return
    raise AssertionError('Changed qualified production, native proof or source dispatch accepted')
for path in ['src/legacy/b1_10_port/headcalc.f90','src/process/mod_surface_gas_energy63.f90','tests/nomacro_science68/verify.py']:
    bad=dict(current);bad[path]='100644 blob '+'0'*40;refuses(bad,lambda p:blob('HEAD',p))
body=blob('HEAD',MODEL).replace(b'q%boundary%bottom_flux=bottom_flux_cm_day',b'q%boundary%bottom_flux=0');bad=dict(current);bad[MODEL]='100644 blob '+oid(body);refuses(bad,lambda p:body if p==MODEL else blob('HEAD',p))
contract=json.loads(blob('HEAD','tests/nomacro_science69/CURRENT_SOURCE_CONTRACT_V1.json'))
for path,rows in contract['shared_inverse_insertions'].items():
    body=blob('HEAD',path).replace(rows[0].encode(),b'',1);bad=dict(current);bad[path]=current[path].rsplit(' ',1)[0]+' '+oid(body);refuses(bad,lambda p:body if p==path else blob('HEAD',p))
for path in ['tests/nomacro_science69/read_joint.py','tests/nomacro_science69/joint_driver69.f90','tests/nomacro_science69/read_native_http.py','tests/nomacro_science68/fsi35_preservation.py','integration/nomacro-science68/FSI35_SOURCE_SUCCESSOR_V1.json','tests/fci/run_fci93_non_m1_fixed_k_qualification.sh','app/hybrid_water/original_output.py']:
    body=blob('HEAD',path)+b'\nUNDECLARED_ORACLE_OR_SOURCE_DRIFT\n';bad=dict(current);bad[path]='100644 blob '+oid(body);refuses(bad,lambda p:body if p==path else blob('HEAD',p))
for path in ['src/undeclared_activation69.f90','tools/undeclared_activation69.py']:
    bad=dict(current);bad[path]='100644 blob '+'0'*40;refuses(bad,lambda p:blob('HEAD',p))
path='integration/nomacro-science69/STATUS.json'
for key,value in [('whole_SWAP_energy_qualified',True),('historical_scientific_equivalence','QUALIFIED')]:
    status=json.loads(blob('HEAD',path));status[key]=value;body=json.dumps(status).encode();bad=dict(current);bad[path]='100644 blob '+oid(body);refuses(bad,lambda p:body if p==path else blob('HEAD',p))
assert count==19,count
print('CURRENT69_EXACT_OPT_IN_AND_NINETEEN_SOURCE_OR_CLAIM_DRIFT_REFUSALS_PASS')
