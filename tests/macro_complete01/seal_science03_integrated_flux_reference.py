"""Preserve independent flux agreement and unresolved quadrature accuracy."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03_integrated_flux_reference import RAW
from run_science03_geometry import RES
from run_science03 import RECORD,sha


def run():
    cases=[]
    for n in (8,16):
        a,b=[json.loads((RAW/(opt+'-'+str(n)+'-result.json')).read_text()) for opt in ('O0','O2')]
        assert a['values']==b['values']
        cases.extend((a,b))
    routes=[json.loads((RAW/(opt+'-'+str(n)+'-route.json')).read_text()) for opt in ('O0','O2') for n in (8,16)]
    assert all(r['returncode']==0 and r['seconds']<20 for r in routes)
    lo,hi=[json.loads((RAW/('O2-'+str(n)+'-result.json')).read_text()) for n in (8,16)]
    q=dict(status='INDEPENDENT_NATIVE_INTEGRATED_FLUX_CONFIRMED_QUADRATURE_ACCURACY_OPEN',
        source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        source='tests/macro_complete01/science03_integrated_flux_reference.f90',cases=4,o0_o2_exact=True,
        independent='Separate Fortran real128 wall/history arithmetic, actual pristine native soil ABI with bounded numerical theta inverse, independent input-only physical prefix/path. Does not import candidate or history Python equations.',
        same_rule8_max_difference=max(c['max_difference_from_candidate'] for c in cases if c['order']==8),
        order8_to16_changes=dict(exchange=hi['values'][0]-lo['values'][0],boundary=hi['values'][1]-lo['values'][1],reference=hi['values'][2]-lo['values'][2]),
        order16_separate_path_defects=dict(matrix=hi['values'][3],macro=hi['values'][4],external=hi['values'][5]),
        max_reference_work=max(c['values'][-1] for c in cases),work_cap=20000,
        max_route_seconds=max(r['seconds'] for r in routes),route_cap=20,
        finding='Independent implementation confirms the declared8point integrated equation, but16point wall/time refinement changes theory by2.38e-8 and produces separate path defects near3.60e-10. No accuracy tolerance or trajectory equivalence is inferred from algebraic closure.',
        next='Qualify an explicit old-source integration rule using sqrt(age at the immutable anchor) as material coordinate. This removes the square-root corner from the analytic theoretical age increment while retaining original material/birth maps. Compare source-only8/16/32/64 and full fixed-path8/16 controls before changing the candidate/native identity or admitting water steps.',
        production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',
        canonical_admission=False,full_macro_goal_achieved=False)
    assert q['same_rule8_max_difference']<2e-14 and q['max_reference_work']<=20000
    output=RECORD/'SCIENCE03_INTEGRATED_FLUX_REFERENCE_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        value=path.read_bytes();digest=hashlib.sha256(value).hexdigest();member='blobs/'+digest
        blobs[member]=value;files.append(dict(path=label,member=member,sha256=digest,bytes=len(value)))
    for p in sorted(RAW.rglob('*')):
        if p.is_file():add('raw/'+p.relative_to(RAW).as_posix(),p)
    for opt in ('O0','O2'):
        folder=Path(RES[opt]['path'])/'worker-science03-integrated-flux-reference'
        for p in sorted(folder.rglob('*')):
            if p.is_file():add('build/'+opt+'/'+p.relative_to(folder).as_posix(),p)
    for name in ('science03_integrated_flux_reference.f90','run_science03_integrated_flux_reference.py','seal_science03_integrated_flux_reference.py'):
        add('source/'+name,Path(__file__).with_name(name))
    add('records/'+output.name,output)
    prior=json.loads((RECORD/'SCIENCE03_INTEGRATED_REFERENCE_CANDIDATE_PRESERVATION.json').read_text())
    assert sha(RECORD/prior['archive'])==prior['sha256']
    archive=RECORD/'SCIENCE03_INTEGRATED_FLUX_REFERENCE_EVIDENCE.zip'
    if archive.exists():raise ValueError('Accepted archives are immutable')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior]),indent=2))
        for name,value in blobs.items():z.writestr(name,value)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            value=z.read(row['member']);assert len(value)==row['bytes'] and hashlib.sha256(value).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive']])
    (RECORD/'SCIENCE03_INTEGRATED_FLUX_REFERENCE_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=json.loads((RECORD/'STATUS.json').read_text());status['science03']['integrated_flux_reference_qualification']=output.name
    status['science03']['integrated_flux_reference_preservation']='SCIENCE03_INTEGRATED_FLUX_REFERENCE_PRESERVATION.json'
    status['next_action']=q['next'];(RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps({k:q[k] for k in ('status','same_rule8_max_difference','order8_to16_changes')}));print(json.dumps(receipt))


if __name__=='__main__':run()
