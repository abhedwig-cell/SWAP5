"""Reuse actual closed E27 C/genuine-S/M and earlier literal E26 authority."""
import hashlib,io,json,pathlib,subprocess,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy27.predecessor import verify as older
from tests.nomacro_energy27.read_http import read as read27
BASE='a1b92baadcd1df91963de3ce7c1afd7aa0061ab0';PREFIX='integration/nomacro-energy27/'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def archive(ref,path,pin):
    body=blob(ref,path);assert H(body)==pin;z=zipfile.ZipFile(io.BytesIO(body));assert z.testzip() is None
    manifest=json.loads(z.read('MANIFEST.json'))
    for name,p in manifest['files'].items():b=z.read(name);assert len(b)==p['bytes'] and H(b)==p['sha256']
    return z
def verify():
    r=json.loads(blob(BASE,PREFIX+'CANONICAL_ADMISSION_RECEIPT.json'));s=json.loads(blob(BASE,PREFIX+'STATUS.json'))
    assert r['canonical_admitted'] and r['actual_C_genuine_S_M_source_and_original_CI_HTTP_pass'] and s['qualified'] and s['canonical_admitted']
    assert r['M']=='f14502265eac8841f917ceeea37c70b16f84c825'
    for actor in ('C','S','M'):assert git('rev-parse',r[actor]+'^{tree}').decode().strip()==r['tree']
    for actor in ('S','M'):assert git('show','-s','--format=%P',r[actor]).decode().split()==[r['P'],r['C']]
    assert set(git('diff','--name-only',r['M'],BASE).decode().splitlines())=={PREFIX+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
    custody=archive(r['admission_data'],r['admission_archive'],r['admission_raw_sha256'])
    actual=json.loads(custody.read('audit/M_SOURCE.json'))
    assert actual['actual_head']==r['M'] and actual['actual_tree']==r['tree']
    assert actual['bounded_original_isothermal_snow_warm_soil_component_qualified'] and actual['maximum_absolute_combined_residual_J_cm2']<=1e-9
    for role,actor in [('PR','S'),('CANONICAL','M')]:
        pin=r['source_HTTPs'][role];body=custody.read('audit/'+('PR1924' if role=='PR' else 'CANONICAL1924')+'_SOURCE_HTTP.zip')
        assert len(body)==pin['bytes'] and H(body)==pin['sha256']
        with zipfile.ZipFile(io.BytesIO(body)) as z:
            member=z.read(pin['member']);assert H(member)==pin['member_sha256'];report=json.loads(member)
        assert report['actual_head']==r[actor] and report['actual_tree']==r['tree']
        assert report['compiler_executions']==report['model_executions']==0
        assert report==json.loads(custody.read('audit/'+('S_SOURCE.json' if actor=='S' else 'M_SOURCE.json')))
    raw=archive(r['raw_data'],r['raw_path'],r['raw_sha256']);manifest=json.loads(raw.read('MANIFEST.json'))
    assert manifest['scientific_source']==r['original_scientific_source'] and manifest['scientific_run']==r['original_scientific_run']
    api=json.loads(raw.read('audit/SCI_NATIVE_API.json'));assert len(api['jobs'])==len(api['artifacts'])==4 and all(j['conclusion']=='success' for j in api['jobs'])
    native_reports=[]
    for item in api['artifacts']:
        body=raw.read('audit/native/'+str(item['id'])+'.zip');assert len(body)==item['size_in_bytes'] and H(body)==item['digest'].split(':')[1]
        report=read27(body,r['original_scientific_source']);assert report==json.loads(raw.read('audit/native/read-'+str(item['id'])+'.json'));native_reports.append(report)
    assert not r['whole_SWAP_energy_qualified'] and not r['whole_snow_application_qualified'] and not r['universal_private_water_crop_rollback_qualified']
    parent=older()
    return dict(status='CLOSED_E27_ACTUAL_C_GENUINE_S_M_ORIGINAL_CI_AND_FOUR_NATIVE_RAW_BYTES_REUSED',
      code_receipt=r,metadata=BASE,closed_E26=parent,original_science=r['original_scientific_source'],raw_sha256=r['raw_sha256'],
      native_contexts_read=len(native_reports),old_scientific_owners_replayed=False,old_owner_HEAD_projected=False,
      compiler_executions=0,model_executions=0,historical_scientific_equivalence='NOT_QUALIFIED')
