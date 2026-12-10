"""Preserve actual canonical phase11 source and original bounded raw roles."""
import hashlib,json,sys,types
from pathlib import Path
from tests.nomacro_science55.current_scope import BASE,ROOT,blob,git

def verify(output):
    assert BASE=='38ab2049f3a7337848e3680a70233d70b82dfa24'
    assert git('show','-s','--format=%P',BASE).decode().split()==['b41d3e09f08b03a5a4af2bbd567a2c3b76d9e748','50d9d618b0c1710edd7f24431133dbfd123eae10']
    for name in ('data.py','read_case.py','preserve.py'):
        assert blob('HEAD','tests/macro_phase11/'+name)==blob(BASE,'tests/macro_phase11/'+name)
    sys.path.insert(0,str(ROOT/'tests/macro_phase11'))
    original=blob(BASE,'tests/macro_phase11/data.py').decode()
    old="(ROOT/'integration/macro-phase11/RAW_CUSTODY.json').read_text()"
    assert original.count(old)==1
    derived=original.replace(old,'source_custody_json',1)
    assert derived.replace('source_custody_json',old,1)==original
    module=types.ModuleType('science55_original_phase11_data')
    module.__file__=str(ROOT/'tests/macro_phase11/data.py')
    module.source_custody_json=blob('HEAD','integration/macro-phase11/RAW_CUSTODY.json').decode()
    exec(compile(derived,module.__file__,'exec'),module.__dict__)
    result=module.verify(output)
    assert result['data_commit']=='0712366677ae5f4dfd8f17998660683669dcd738'
    assert result['raw_roles']==213 and result['actual_source_roles']==1220
    assert result['complete']and result['four_host_optimization_native_images_exact']
    return dict(actual_canonical_M=BASE,actual_code_C='50d9d618b0c1710edd7f24431133dbfd123eae10',
        PR=1987,original_bounded_science=result,
        no_new_genuine_C_S_M_custody_claim=True,
        immutable_reader_arithmetic_inverse_exact=True,
        sparse_custody_access_only_derived_from_actual_Git_object=True,
        original_reader_sha256=hashlib.sha256(original.encode()).hexdigest(),closed_source_owner_executed=False,
        closed_owner_HEAD_projected=False,compiler_executions=0,model_executions=0)
