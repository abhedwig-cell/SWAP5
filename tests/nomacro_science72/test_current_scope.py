"""Mutation controls for physical-source, ABI and qualification boundaries."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_science72.current_scope import check,tree,validate
from tests.nomacro_science71.git_bytes import blobs

def main():
    result=check();now=tree('HEAD')
    contract=json.loads((Path(__file__).parent/'CURRENT_SOURCE_CONTRACT_V1.json').read_bytes())
    paths=set(contract['fixed_source_sha256'])|set(contract.get('shared_inverse_insertions',{}))|{'src/process/mod_surface_gas_energy63.f90','src/process/mod_joint_water_energy66.f90','integration/nomacro-science72/STATUS.json','tests/nomacro_science71/verify_candidate.py'}
    original=blobs('HEAD',paths)
    cases=[]
    p='src/process/mod_surface_gas_energy63.f90';assert original[p].count(b'if(bottom72%conductance_J_m2_K>0)')==1
    cases.append((p,original[p].replace(b'if(bottom72%conductance_J_m2_K>0)',b'if(bottom72%conductance_J_m2_K>=0)',1),'zero-contact signed-zero path changed'))
    cases.append((p,original[p].replace(b'retention=0,albedo',b'retention=1,albedo',1),'old public type changed'))
    p='src/process/mod_profile_gas_soil_energy62.f90';cases.append((p,original[p]+b'! undeclared physical owner edit\n','underlying physical owner changed'))
    p='tests/nomacro_science71/verify_candidate.py';cases.append((p,original[p]+b'\n# projected old owner\n','sealed71 owner changed'))
    p='integration/nomacro-science72/STATUS.json';status=json.loads(original[p]);status['whole_SWAP_energy_qualified']=True
    cases.append((p,(json.dumps(status)+'\n').encode(),'unsupported global energy promotion'))
    p='.github/workflows/fci-canonical.yml';cases.append((p,original[p].replace(b'if [[ -f tests/nomacro_science72/verify.py ]]; then',b'if [[ -f tests/nomacro_science72/missing.py ]]; then',1),'new current dispatch bypassed'))
    rejected=[]
    for path,body,label in cases:
        assert body!=original[path]
        changed=dict(now);changed[path]='100644 blob '+hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
        try:validate(changed,lambda p:body if p==path else original[p])
        except AssertionError:rejected.append(label)
        else:raise AssertionError(('Mutation admitted',label))
    assert len(rejected)==6
    print(json.dumps(dict(status='ACTUAL72_SOURCE_BOUNDARY_AND_SIX_MUTATION_CONTROLS_PASSED',actual_head=result['actual_head'],rejected=rejected,compiler_executions=0,model_executions=0)))

if __name__=='__main__':main()
