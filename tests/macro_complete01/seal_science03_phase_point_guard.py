"""Append-only preservation of the affected prepared-point ABI regression."""
import hashlib
import json
from pathlib import Path
import zipfile
from run_science03 import REPO,RECORD,sha
from run_science03_phase_state import RAW,HERE

def load(p):return json.loads(Path(p).read_text())
def run():
    raw=RAW/'point-regression';sources=set();artifacts={};values={}
    original=load(RECORD/'SCIENCE03_MATERIAL_EXCHANGE_PRESERVATION.json')
    assert sha(RECORD/original['archive'])==original['sha256']
    with zipfile.ZipFile(RECORD/original['archive']) as z:
        rows=json.loads(z.read('MANIFEST.json'))['files']
        for opt in ('O0','O2'):
            r=load(raw/(opt+'-result.json'));values[opt]=r
            old=json.loads(z.read(next(row['member'] for row in rows if row['path']=='raw/'+opt+'-result.json')))
            assert r['cases']==old['cases'] and r['invalid_controls']==9 and r['direct_owned_preparation_and_rate_work']==24
            assert r['seconds']<20
            b=load(raw/(opt+'-build.json'))
            for kind,entry in b['outputs'].items():
                assert entry['recipe']['returncode']==0 and sha(entry['executable'])==entry['executable_sha256']
                artifacts['native/'+opt+'-'+kind+'.exe']=Path(entry['executable'])
                for label,digest in entry['source_sha256'].items():assert sha(REPO/label)==digest;sources.add(REPO/label)
    assert values['O0']['cases']==values['O2']['cases']
    prior=load(RECORD/'SCIENCE03_PHASE_STATE_PRESERVATION.json');assert sha(RECORD/prior['archive'])==prior['sha256']
    q=dict(status='PREPARED_POINT_COMPONENT_AFTER_PHASE_TYPE_AND_GUARD_CHANGE_REQUALIFIED',
        scope='Recompile the affected separate prepared-point material component against the new public state type. All six original point-rule cases, actual owned preparation,9negative controls, shared budget refusal and direct retry remain exact to the original accepted O0/O2 evidence. The new epoch0 guard does not change any active-only result.',
        maximum_absolute_real128_error=values['O0']['maximum_absolute_reference_error'],
        O0_O2_and_original_all_cases_exact=True,shared_preparation_and_rate_work=24,
        maximum_compile_plus_regression_seconds=max(v['seconds'] for v in values.values()),
        phase_state_evidence=prior,original_point_evidence=original,
        hydraulic_phase_solver_admission=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    output=RECORD/'SCIENCE03_PHASE_POINT_GUARD_QUALIFICATION.json';output.write_text(json.dumps(q,indent=2)+'\n')
    files=[];blobs={}
    def add(label,path):
        data=Path(path).read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)));blobs[member]=data
    for path in sorted(raw.rglob('*')):
        if path.is_file():add('raw/'+path.relative_to(raw).as_posix(),path)
    for label,path in artifacts.items():add(label,path)
    for path in sorted(sources):add('source/'+path.relative_to(REPO).as_posix(),path)
    for name in ('run_science03_phase_state.py','run_science03_material_exchange.py',Path(__file__).name):add('source/'+name,HERE/name)
    add('records/'+output.name,output)
    archive=RECORD/'SCIENCE03_PHASE_POINT_GUARD_EVIDENCE.zip'
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(files=files,required_prior_archives=[prior,original]),indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for row in files:
            data=z.read(row['member']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[prior['archive'],original['archive']])
    (RECORD/'SCIENCE03_PHASE_POINT_GUARD_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=load(RECORD/'STATUS.json');status['science03']['native_phase_point_regression']=output.name
    status['science03']['native_phase_point_preservation']='SCIENCE03_PHASE_POINT_GUARD_PRESERVATION.json'
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(q['status']);print(json.dumps(receipt))
if __name__=='__main__':run()
