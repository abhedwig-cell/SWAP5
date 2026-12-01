"""One fixed local candidate discriminator per original native optimization."""
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_reference_history import ReferenceOwner
from science03_integrated_reference_candidate import IntegratedReferenceCandidate
from science03_integrated_reference_certificate import IntegratedCertificate
from science03_active_reference_cycle import ActiveCycleModel
from science03_absorption_epoch import core
from science03_original_soil import Soil
from science03_contact_memory import encoded
from science03_coupled_path import WorkLimit
from science03_native_interval import I
from run_science03_active_reference_cycle import RAW as PREVIOUS
from run_science03_common_contact_reference import SOILS
from run_science03 import RECORD,sha

RAW=PREVIOUS.parent/'integrated-reference-candidate';RAW.mkdir(exist_ok=True)
AGE_RAW=PREVIOUS.parent/'source-age-candidate'


def child(opt,source_age=False):
    begin=time.monotonic()
    root=AGE_RAW if source_age else RAW;root.mkdir(exist_ok=True)
    soil=Soil(json.loads((SOILS/('soil-build-'+opt+'.json')).read_text()),1)
    cal=json.loads((RECORD/'SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json').read_text())['original_parlange'][0]
    previous=ActiveCycleModel(soil,cal)
    anchor=core(previous.restore((PREVIOUS/(opt+'-youngs-prefix.bin')).read_bytes()))
    if source_age:
        from science03_source_age_history import SourceAgeOwner
        owner=SourceAgeOwner(soil,cal,hashlib.sha256(encoded(asdict(anchor))).hexdigest())
    else:owner=ReferenceOwner(soil,cal,hashlib.sha256(encoded(asdict(anchor))).hexdigest())
    old=owner.initial(anchor);model=IntegratedReferenceCandidate(owner)
    step=json.loads((PREVIOUS/'refinement-64.json').read_text())['steps'][0]['segments'][0]
    end=step['end'];dt=end-anchor.time;h=.5-step['integrated_boundary']/(dt*.001)
    before=owner.native(old)
    used,tick=owner.budget(20000)
    certificate=None
    try:
        if source_age:model.source_cache=owner.prepare(old,tick)
        proof=IntegratedCertificate(model,old,end,tick)
        certificate=proof.certify()
        if certificate['status']!='EXACTLY_ONE_ROOT':raise WorkLimit('Integrated root count '+certificate['status'])
        proof_work=used[0]
        root_case=certificate['roots'][0];derivative=I(*root_case['derivative'])
        left=I(root_case['head'][0])-I(*root_case['left_residual'])/derivative
        right=I(root_case['head'][1])-I(*root_case['right_residual'])/derivative
        lo=max(left.lo,right.lo);hi=min(left.hi,right.hi)
        if lo>=hi:raise WorkLimit('Certified derivative root enclosure empty')
        certificate['numerical_bracket']=dict(head=[str(lo),str(hi)],
            source='Intersection of endpoint mean-value enclosures using the certified positive derivative; no old end-rate root used')
        candidate,info=model.local_root(old,end,float(lo),float(hi),cap=20000-used[0])
        used[0]+=info['work_evaluations']
        binding,_=proof.evaluate(I(candidate.head))
        difference=max(abs(float(binding.v.lo)-info['matrix_residual']),abs(float(binding.v.hi)-info['matrix_residual']))
        assert difference<2e-14
        result=dict(status='SELECTED_REAL_ROOT_CERTIFIED_WATER_OWNER_NOT_ACCEPTED',candidate=asdict(candidate),info=info,
                    certificate=certificate,proof_work=proof_work,combined_work=used[0],
                    real_equation_binding=dict(residual=binding.v.record(),max_native_difference=difference))
    except WorkLimit as exc:
        result=dict(status='REFUSED',reason=str(exc),root_trace=getattr(exc,'root_trace',[]),work=getattr(exc,'work_evaluations',None),
                    proof_work=used[0],certificate=certificate)
    assert owner.native(old)==before
    result.update(optimization=opt,source_age=source_age,seconds=time.monotonic()-begin,old_reference_native_unchanged=True,
        original_retained_head=h,reference_source_sha256=sha(Path(__file__).with_name('science03_reference_history.py')),
        candidate_source_sha256=sha(Path(__file__).with_name('science03_integrated_reference_candidate.py')),
        certificate_source_sha256=sha(Path(__file__).with_name('science03_integrated_reference_certificate.py')),
        runner_source_sha256=sha(Path(__file__)),
        accepted_water_step=False,selected_root_count=certificate['status'] if certificate else 'UNKNOWN',full_profile_root_count='UNKNOWN',
        scope='Exactly one own.5prefix and one retained small process dt; selected growing-support real equation proof, no full field model or event/native water-owner admission.')
    if source_age:
        result['age_source_sha256']=sha(Path(__file__).with_name('science03_source_age_history.py'))
        result['source_identity']=owner.identity()
        if result['status']!='REFUSED':
            path=root/(opt+'-reference.bin');path.write_bytes(owner.native(candidate.history))
            result['reference_native_sha256']=sha(path)
            result['prepared_source_values']=len(model.source_cache.values)
    (root/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','status','seconds')}))
    if result['status']=='REFUSED':print(json.dumps(dict(reason=result['reason'],work=result['work'],proof_work=result['proof_work'])))
    else:print(json.dumps({k:result['info'][k] for k in ('work_evaluations','matrix_residual','macro_residual','external_residual')}))


if __name__=='__main__':
    if len(sys.argv)==3:child(sys.argv[1],sys.argv[2]=='--source-age')
    elif len(sys.argv)==2 and sys.argv[1]=='--source-age':
        AGE_RAW.mkdir(exist_ok=True)
        for opt in ('O0','O2'):
            t=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,'--source-age'],capture_output=True,text=True,timeout=20)
            (AGE_RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-t),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
    elif len(sys.argv)==2:child(sys.argv[1])
    else:
        for opt in ('O0','O2'):
            t=time.monotonic()
            r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-t),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True)
            assert r.returncode==0
