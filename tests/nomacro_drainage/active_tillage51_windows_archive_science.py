"""Read both actual Windows thermal cohorts from original retained Git bytes."""
from contextlib import ExitStack
from pathlib import Path
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from active_tillage51_cohort_archive_science import audit_cohort
R=Path(__file__).resolve().parents[2]
DATA='4da83146522c63bda501913177771d1bb2d39c09'
SOURCE='8ee059d6a006f5cdb03df4c26224bf832ddc3caf'
STEM='TILLAGE51_WINDOWS_SIXTEEN_THERMAL_FULL35DAY_NATIVE_PUBLIC_RAW_V1'
W='C:/Users/Veldh012/SWAP5-work/01a1e8b4-228b-75f1-8ac4-b07ca1e15713-a9ded600'

def audit(proof=None):
    proof=proof or GitArchiveSource(R,DATA);records=[]
    with ExitStack() as stack:
        store=Archive(proof,STEM,stack)
        assert store.record['sha256']=='48564f8e421f31030bad3616961b85c1a6728cc625541f04c044e321a1f76b8e'
        def resolve(path):
            value=str(path).replace('\\','/').rstrip('/')
            for prefix,target in ((W+'/evidence/','evidence/'),(W+'/','work/')):
                if value.startswith(prefix):return store.view(target+value[len(prefix):])
            raise AssertionError('Unmapped original Windows51 path '+value)
        for opt in ('O0','O2'):
            records.extend(audit_cohort(store,'evidence/t51w'+opt[-1]+'p1',resolve,SOURCE,opt,'Windows'))
        for name in store.names:store.get(name)
    assert len(records)==16 and sum(c['compiled_refusals'] for c in records)==216
    return dict(status='SIXTEEN_WINDOWS51_THERMAL_ORIGINAL_LAWS_NATIVE_PUBLIC_INDEPENDENT_GIT_PASS',actual_data=proof.revision,contexts=records,actual_primary_days=560,exact_cold_windows=sum(len(c['science']['cold']) for c in records),compiled_refusals=216,genuine_compiled=32,public_endpoints=64,early_refusals=48,model_executions=0,compiler_executions=0,original_SOURCE_BUILD_or_native_rebound=False)
