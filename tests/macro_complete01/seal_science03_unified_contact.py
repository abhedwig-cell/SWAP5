"""Preserve selected unified material-history controls, including failures."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from run_science03 import RECORD,sha
from run_science03_unified_contact import RAW


def run():
    q=json.loads((RECORD/'SCIENCE03_UNIFIED_CONTACT_QUALIFICATION.json').read_text())
    assert q['cases']==32 and q['o0_o2_state_native_exact'] and not q['full_macro_goal_achieved']
    files=[];blobs={}
    def add(label,path):
        data=path.read_bytes();digest=hashlib.sha256(data).hexdigest();member='blobs/'+digest
        blobs[member]=data;files.append(dict(path=label,member=member,sha256=digest,bytes=len(data)))
    for path in sorted(RAW.rglob('*')):
        if path.is_file():add('raw/'+path.relative_to(RAW).as_posix(),path)
    add('audit/unified-before-exact-birth-endpoints.zip',RAW.parent/'unified-before-exact-birth-endpoints.zip')
    for opt in ('O0','O2'):
        for n in (4,8,16):
            for method in (1,2):
                # Preserve all auxiliary records for the new independent limits.
                for path in sorted((RAW.parent/'newborn-mean').glob(opt+'-F-N'+str(n)+'-M'+str(method)+'-variable*')):
                    add('independent/'+path.name,path)
    for name in ('science03_unified_contact.py','run_science03_unified_contact.py',
                 'assess_science03_unified_contact.py','seal_science03_unified_contact.py'):
        add('source/'+name,Path(__file__).with_name(name))
    for name in ('SCIENCE03_UNIFIED_CONTACT_CONTRACT.json','SCIENCE03_UNIFIED_CONTACT_QUALIFICATION.json'):
        add('records/'+name,RECORD/name)
    priors=[]
    for stem in ('SCIENCE03_NATIVE_ROOT','SCIENCE03_REFERENCE_BASIS','SCIENCE03_COMMON_CONTACT','SCIENCE03_NEWBORN_MEAN'):
        prior=json.loads((RECORD/(stem+'_PRESERVATION.json')).read_text())
        assert sha(RECORD/prior['archive'])==prior['sha256'];priors.append(prior)
    manifest=dict(format='CONTENT_ADDRESSED_SCIENTIFIC_EVIDENCE_V1',files=files,required_prior_archives=priors,
                  source_checkpoint=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
                  scope='Selected unsaturated material-wall numerical composition. All failed endpoint diagnostics retained. No full root-count or production admission.')
    archive=RECORD/'SCIENCE03_UNIFIED_CONTACT_EVIDENCE.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(manifest,indent=2))
        for member,data in blobs.items():z.writestr(member,data)
    with zipfile.ZipFile(archive) as z:
        for item in json.loads(z.read('MANIFEST.json'))['files']:
            data=z.read(item['member']);assert len(data)==item['bytes'] and hashlib.sha256(data).hexdigest()==item['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
                 blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[x['archive'] for x in priors])
    (RECORD/'SCIENCE03_UNIFIED_CONTACT_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=json.loads((RECORD/'STATUS.json').read_text())
    status['stage']='SCIENCE03_UNSATURATED_UNIFIED_MATERIAL_OWNER_NUMERICALLY_QUALIFIED_SELECTED'
    status['current_hypothesis']='One unsaturated material-wall owner now composes native hydraulic/Darcy feedback, common reference, continuous births/deaths and dynamic capacity. Thirty-two selected O0/O2 routes pass with exact native/rollback/retry. End-rate and integrated methods approach the same selected limits; reduced Darcy positivity favors end-rate for further phase composition. Numerical roots only: full unified root count and original day66 root remain UNKNOWN; whole production science remains RouteC.'
    status['next_action']='Define and qualify saturation/desaturation and empty-stock phase composition for the same material-history owner; retain physical topology, original perched criterion and bounded budgets. Establish applicable mathematical root/phase guards before production integration. Reconcile canonical before integration, then qualify day65/66, full481-day/cold and independent application. Do not inherit a restricted scalar proof or launch unchanged field periods.'
    status['science03']['unified_contact_qualification']='SCIENCE03_UNIFIED_CONTACT_QUALIFICATION.json'
    status['science03']['unified_contact_preservation']='SCIENCE03_UNIFIED_CONTACT_PRESERVATION.json'
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps(receipt))


if __name__=='__main__':run()
