"""Inherit closed genuine E26/source/CI/physics at its original identities."""
import hashlib,io,json,subprocess,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='377eee4e0d5f20a520f8775046a74d58aa164b5a';PREFIX='integration/nomacro-energy26/'
H=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)
def blob(ref,path):return git('cat-file','blob',ref+':'+path)
def archive(ref,path,pin):
    b=blob(ref,path);assert H(b)==pin;z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None
    m=json.loads(z.read('MANIFEST.json'))
    for n,p in m['files'].items():b=z.read(n);assert len(b)==p['bytes'] and H(b)==p['sha256']
    return z
def verify():
    receipt=json.loads(blob(BASE,PREFIX+'CANONICAL_ADMISSION_RECEIPT.json'));status=json.loads(blob(BASE,PREFIX+'STATUS.json'))
    assert receipt['canonical_admitted'] and status['qualified'] and status['canonical_admitted']
    assert receipt['actual_C_genuine_S_M_source_and_original_CI_HTTP_pass']
    assert receipt['M']=='e9655048515ccbd2f1cff6ad113524adbb868ac3'
    for actor in ('C','S','M'):assert git('rev-parse',receipt[actor]+'^{tree}').decode().strip()==receipt['tree']
    for actor in ('S','M'):assert git('show','-s','--format=%P',receipt[actor]).decode().split()==[receipt['P'],receipt['C']]
    assert set(git('diff','--name-only',receipt['M'],BASE).decode().splitlines())=={PREFIX+n for n in ('STATUS.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}
    z=archive(receipt['admission_data'],receipt['admission_archive'],receipt['admission_raw_sha256'])
    current=json.loads(z.read('actors/M/M.json'));assert current['actual_head']==receipt['M'] and current['actual_tree']==receipt['tree']
    assert current['compiler_executions']==current['model_executions']==0
    assert current['original_science_source']==receipt['original_scientific_source']
    assert current['maximum_absolute_period_residual_J_cm2']<=1e-9
    assert current['complete_new_semantic_heat_owner_refusal_bytes']==204
    for role,actor in [('PR','S'),('canonical','M')]:
        r=receipt['source_HTTPs'][role];body=z.read('audit/'+('PR1922' if role=='PR' else 'CANONICAL1922')+'_SOURCE_HTTP.zip')
        assert len(body)==r['bytes'] and H(body)==r['sha256']
        h=zipfile.ZipFile(io.BytesIO(body));member=h.read(r['member']);assert H(member)==r['member_sha256']
        report=json.loads(member);assert report['actual_head']==receipt[actor] and report['actual_tree']==receipt['tree']
        assert report['compiler_executions']==report['model_executions']==0
        if actor=='M':assert report==current
    actors=receipt['source_actor_checkpoint'];a=archive(actors['data_commit'],actors['path'],actors['sha256'])
    for actor in ('C','S'):
        report=json.loads(a.read('actors/'+actor+'/'+actor+'.json'))
        assert report['actual_head']==receipt[actor] and report['actual_tree']==receipt['tree']
        if actor=='S':
            r=receipt['source_HTTPs']['PR'];h=zipfile.ZipFile(io.BytesIO(z.read('audit/PR1922_SOURCE_HTTP.zip')))
            assert json.loads(h.read(r['member']))==report
    index=json.loads(blob(receipt['raw_data'],receipt['raw_parts_index']));parts=[]
    for p in index['parts']:
        b=blob(receipt['raw_data'],p['path']);assert len(b)==p['bytes'] and H(b)==p['sha256'];parts.append(b)
    body=b''.join(parts);assert len(body)==index['bytes'] and H(body)==receipt['raw_sha256']
    raw=zipfile.ZipFile(io.BytesIO(body));assert raw.testzip() is None;m=json.loads(raw.read('MANIFEST.json'))
    for n,p in m['files'].items():b=raw.read(n);assert len(b)==p['bytes'] and H(b)==p['sha256']
    api=json.loads(raw.read('audit/SCI_NATIVE_API.json'))
    assert api['source']==receipt['original_scientific_source'] and api['run']==receipt['original_scientific_run']
    assert len(api['jobs'])==len(api['artifacts'])==4 and all(j['conclusion']=='success' for j in api['jobs'])
    for a in api['artifacts']:
        b=raw.read('audit/'+str(a['id'])+'.zip');assert len(b)==a['size_in_bytes'] and H(b)==a['digest'].split(':')[1]
    assert not receipt['strict_all_private_B1_workspace_restored'] and not receipt['original_B1_numerical_correction_justified']
    assert not receipt['whole_SWAP_energy_qualified'] and not receipt['universal_private_water_crop_rollback_qualified']
    return dict(status='ACTUAL_CLOSED_E26_C_GENUINE_S_M_ORIGINAL_CI_AND_FULL_RAW_BYTES_REUSED',
        code_receipt=receipt,metadata=BASE,original_science=receipt['original_scientific_source'],
        raw_sha256=receipt['raw_sha256'],closed_E25_and_macro06=current['closed_E25']['status']+'/'+current['closed_macro06']['status'],
        old_scientific_owners_replayed=False,old_compiled_identities_relabelled=False,
        compiler_executions=0,model_executions=0,historical_scientific_equivalence='NOT_QUALIFIED')
