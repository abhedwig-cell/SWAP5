"""Preserve derived activation history contract and independent onset limits."""
import hashlib
import json
from pathlib import Path
import zipfile
from audit_science03_desaturation_onset import RAW
from run_science03 import RECORD,sha


def run():
    q=json.loads((RECORD/'SCIENCE03_DESATURATION_ONSET_QUALIFICATION.json').read_text())
    assert q['exact_half_exponent_control'] and q['actual_layer1_asymptotic_remainder_decreases']
    assert q['matrix_stock_and_kernel_exchange_balance_pass'] and not q['full_macro_goal_achieved']
    files=[];blobs={}
    def add(label,path):
        value=path.read_bytes();digest=hashlib.sha256(value).hexdigest();member='blobs/'+digest
        blobs[member]=value;files.append(dict(path=label,member=member,sha256=digest,bytes=len(value)))
    add('raw/raw.json',RAW/'raw.json')
    for name in ('audit_science03_desaturation_onset.py','seal_science03_desaturation_onset.py'):
        add('source/'+name,Path(__file__).with_name(name))
    for name in ('SCIENCE03_DESATURATION_MEMORY_CONTRACT.json','SCIENCE03_DESATURATION_ONSET_QUALIFICATION.json','SCIENCE03_REFERENCE_BASIS_QUALIFICATION.json'):
        add('records/'+name,RECORD/name)
    priors=[]
    for stem in ('SCIENCE03_REFERENCE_BASIS','SCIENCE03_UNIFIED_PHASE'):
        r=json.loads((RECORD/(stem+'_PRESERVATION.json')).read_text());assert sha(RECORD/r['archive'])==r['sha256'];priors.append(r)
    archive=RECORD/'SCIENCE03_DESATURATION_ONSET_EVIDENCE.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('MANIFEST.json',json.dumps(dict(format='CONTENT_ADDRESSED_SCIENTIFIC_EVIDENCE_V1',files=files,required_prior_archives=priors),indent=2))
        for name,value in blobs.items():z.writestr(name,value)
    with zipfile.ZipFile(archive) as z:
        for row in json.loads(z.read('MANIFEST.json'))['files']:
            value=z.read(row['member']);assert len(value)==row['bytes'] and hashlib.sha256(value).hexdigest()==row['sha256']
    receipt=dict(archive=archive.name,sha256=sha(archive),bytes=archive.stat().st_size,logical_files=len(files),
        blobs=len(blobs),all_members_read_and_hash_verified=True,required_prior_archives=[r['archive'] for r in priors])
    (RECORD/'SCIENCE03_DESATURATION_ONSET_PRESERVATION.json').write_text(json.dumps(receipt,indent=2)+'\n')
    status=json.loads((RECORD/'STATUS.json').read_text())
    status['stage']='SCIENCE03_ONE_WAY_PHASE_QUALIFIED_AND_DESATURATION_ACTIVATION_CONTRACT_DERIVED'
    status['current_hypothesis']+=' The desaturation contract now distinguishes physical wet-birth age from absorption activation: close the old absorption epoch at saturation, retain its cumulative history, and open a fresh theta_s/zero-active-reference epoch on release. The exact alpha1/2 drainage limit and original-layer1 near-onset asymptotic/refinement controls support that contract; no native cyclic implementation or finite-pore drainage qualification is claimed.'
    status['next_action']='Implement explicit absorption activation time, active theoretical reference and separately retained cumulative closed-epoch contribution in the same intrinsic-basis phase owner. Keep wet-birth geometry unchanged and use a new typed codec; never silently revive S3P00001 sorption histories or subtract large all-time counters to recover a tiny deficit. Qualify native-coupled drainage/release and one complete phase cycle O0/O2 within20seconds, then arbitrary-prefix saturation/root guards, complete topology/history cost and field/canonical integration.'
    status['science03']['desaturation_memory_contract']='SCIENCE03_DESATURATION_MEMORY_CONTRACT.json'
    status['science03']['desaturation_onset_qualification']='SCIENCE03_DESATURATION_ONSET_QUALIFICATION.json'
    status['science03']['desaturation_onset_preservation']='SCIENCE03_DESATURATION_ONSET_PRESERVATION.json'
    (RECORD/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps(receipt))


if __name__=='__main__':run()
