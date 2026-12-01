"""Cold component native, source-cache independence and query-set controls."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_original_soil import Soil
from science03_source_age_history import SourceAgeOwner
from science03_reference_history import ReferenceOwner


def cold(build_path,calibration_path,payload_path,anchor_hash):
    # This branch reads no previous candidate, prefix, run output or registry.
    soil=Soil(json.loads(Path(build_path).read_text()),1)
    cal=json.loads(Path(calibration_path).read_text())['original_parlange'][0]
    owner=SourceAgeOwner(soil,cal,anchor_hash);state=owner.restore(Path(payload_path).read_bytes())
    frame=state.future[0]
    births=[owner.birth_reference(state,len(state.anchor.cohorts),frame.left+(frame.right-frame.left)*f)[0] for f in (.1,.4,.7)]
    print(json.dumps(dict(native_sha256=hashlib.sha256(owner.native(state)).hexdigest(),reference=owner.reference(state)[0],births=births)))


def child(opt):
    from run_science03_integrated_reference_candidate import AGE_RAW as RAW
    from run_science03_common_contact_reference import SOILS
    from run_science03 import RECORD,sha
    begin=time.monotonic()
    build_path=SOILS/('soil-build-'+opt+'.json');calibration_path=RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json'
    soil=Soil(json.loads(build_path.read_text()),1);cal=json.loads(calibration_path.read_text())['original_parlange'][0]
    result=json.loads((RAW/(opt+'-result.json')).read_text());payload_path=RAW/(opt+'-reference.bin')
    anchor_hash=result['source_identity']['anchor_sha256']
    owner=SourceAgeOwner(soil,cal,anchor_hash);state=owner.restore(payload_path.read_bytes())
    before=owner.native(state)
    values=json.loads((RAW.parent/'source-age-queryset'/(opt+'-32-result.json')).read_text())['rows']
    used,tick=owner.budget(20000);prepared=owner.prepare(state,tick)
    rows=[]
    for fraction,reference,_ in values:
        t=state.anchor.time+(state.time-state.anchor.time)*fraction
        cached=owner.value(state,t,tick,cache=prepared);uncached=owner.value(state,t,tick)
        assert cached==uncached
        rows.append(dict(fraction=fraction,reference=cached,fortran_reference=reference,difference=abs(cached-reference)))
    assert max(r['difference'] for r in rows)<2e-15
    old_owner=ReferenceOwner(soil,cal,anchor_hash)
    try:old_owner.restore(before)
    except ValueError:pass
    else:raise AssertionError('Changed source rule accepted by old native identity')
    frame=state.future[0]
    births=[owner.birth_reference(state,len(state.anchor.cohorts),frame.left+(frame.right-frame.left)*f)[0] for f in (.1,.4,.7)]
    r=subprocess.run([sys.executable,'-B',__file__,'--cold',str(build_path),str(calibration_path),str(payload_path),anchor_hash],capture_output=True,text=True,timeout=20)
    cold_result=dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr)
    (RAW/(opt+'-cold.json')).write_text(json.dumps(cold_result,indent=2)+'\n');assert r.returncode==0,cold_result
    observed=json.loads(r.stdout)
    assert observed['native_sha256']==sha(payload_path) and observed['reference']==owner.reference(state)[0] and observed['births']==births
    assert owner.native(state)==before
    result=dict(optimization=opt,seconds=time.monotonic()-begin,cache_and_uncached_exact=True,
        independent_query_set=rows,max_fortran_difference=max(r['difference'] for r in rows),
        counted_comparison_work=used[0],work_cap=20000,cold_native_and_reference_exact=True,
        old_source_identity_refused=True,births=births,reference=owner.reference(state)[0],
        source_sha256=sha(Path(__file__)),scope='Source/reference component on the retained candidate only; no complete water native or trajectory admission.')
    (RAW/(opt+'-native-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','seconds','max_fortran_difference','counted_comparison_work')}))


if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--cold':cold(*sys.argv[2:])
    elif len(sys.argv)==2:child(sys.argv[1])
    else:
        from run_science03_integrated_reference_candidate import AGE_RAW as RAW
        for opt in ('O0','O2'):
            t=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-native-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-t),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
