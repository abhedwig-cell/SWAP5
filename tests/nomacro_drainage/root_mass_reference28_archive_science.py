"""Independent immutable byte views; no restored producer paths or model execution."""
from decimal import Decimal,localcontext
import hashlib,io,json,zipfile
from root_mass_reference28_science import audit as ubuntu_audit
from root_mass_reference28_windows_science import audit as windows_audit
SHA=lambda b:hashlib.sha256(b).hexdigest()
EXPECTED={
 'ROOT_CONCENTRATION28_WINDOWS_CURRENT_AND_SOURCE_RAW_V1':'b1c0bb05dfc335d3e170c003d9e755a91624516e605047ba536c9060de360e73',
 'ROOT_CONCENTRATION28_ORIGINAL_CI_CUSTODY_AND_FAILURES_RAW_V1':'ccb661d0290a21db814bae4847156e70883c8cab7bd3cc75d7aeda1b5a4ac228',
 'ROOT_CONCENTRATION28_UBUNTU_O0_ORIGINAL_RAW_V1':'c4ee6e2946a22f549133c467252b9af029e9fb53a5c8ed549ff2303890a20142',
 'ROOT_CONCENTRATION28_UBUNTU_O2_ORIGINAL_RAW_V1':'9f7a5d06906ada5699e304806d8d06366733b8eac1985e3930d5463c95985bb8'}


class ZipMember:
    """An explicit archive member view, deliberately not an OS path."""
    def __init__(self,archive,name):
        assert not name.startswith('/') and '..' not in name.split('/') and '\\' not in name
        self.archive,self.name=archive,name
    def __truediv__(self,name):return ZipMember(self.archive,self.name+'/'+str(name))
    def read_bytes(self):return self.archive.read(self.name)
    def read_text(self):return self.read_bytes().decode('utf8')


def archive(proof,stem):
    record=json.loads((proof/(stem+'.json')).read_text());raw=(proof/(stem+'.zip')).read_bytes()
    assert SHA(raw)==record['sha256']==EXPECTED[stem] and len(raw)==record['bytes']
    z=zipfile.ZipFile(io.BytesIO(raw));assert z.testzip() is None
    assert sorted(z.namelist())==sorted(record['members']) and len(z.namelist())==record['member_count']
    for name,item in record['members'].items():
        raw=z.read(name);assert len(raw)==item['bytes'] and SHA(raw)==item['sha256']
    return z


def report_value(value):
    """Keep exact decimal spellings at the public JSON reporting boundary."""
    if isinstance(value,Decimal):return str(value)
    if isinstance(value,dict):return {key:report_value(item) for key,item in value.items()}
    if isinstance(value,list):return [report_value(item) for item in value]
    if value is None or isinstance(value,(str,int,float,bool)):return value
    raise TypeError('Unsupported public report value: '+type(value).__name__)


def observe(proof,original_research):
    windows=archive(proof,'ROOT_CONCENTRATION28_WINDOWS_CURRENT_AND_SOURCE_RAW_V1')
    custody=archive(proof,'ROOT_CONCENTRATION28_ORIGINAL_CI_CUSTODY_AND_FAILURES_RAW_V1')
    for opt in ['O0','O2']:archive(proof,'ROOT_CONCENTRATION28_UBUNTU_'+opt+'_ORIGINAL_RAW_V1').close()
    try:
        current=windows_audit(ZipMember(windows,'Windows/local'),ZipMember(windows,'Windows/source/proof/RESULT.json'),original_research)
        with localcontext() as ctx:
            ctx.prec=80
            o0,rows0=ubuntu_audit(proof/'ROOT_CONCENTRATION28_UBUNTU_O0_ORIGINAL_RAW_V1.zip','O0')
            o2,rows2=ubuntu_audit(proof/'ROOT_CONCENTRATION28_UBUNTU_O2_ORIGINAL_RAW_V1.zip','O2')
            assert rows0==rows2
        for run,source,conclusion in [(46663066789,'c3bf02fb69914761bbf5957174939f1934aec375','failure'),
                                     (46663338002,'73229ba8c5e88e9b44aee5f5a2891f94ae8e3d5a','success')]:
            api=json.loads(custody.read(f'CI/RUN_{run}_TERMINAL_ORIGINAL_API.json'))
            jobs=json.loads(custody.read(f'CI/RUN_{run}_TERMINAL_ORIGINAL_JOBS.json'))
            assert api['id']==run and api['head_sha']==source and api['conclusion']==conclusion and api['status']=='completed'
            assert len(jobs['jobs'])==2 and all(j['run_id']==run and j['head_sha']==source and j['conclusion']==conclusion and j['status']=='completed' for j in jobs['jobs'])
            for job in jobs['jobs']:
                log=custody.read(f'CI/JOB_{job["id"]}_TERMINAL_ORIGINAL.log')
                assert log
                if conclusion=='failure':
                    assert b'Process completed with exit code 2' in log and b"error: 'candidate'" in log
        official=json.loads(custody.read('CI/RUN_46663338002_TERMINAL_ORIGINAL_ARTIFACTS.json'))
        expected={'root-concentration28-O0':(15495332793,EXPECTED['ROOT_CONCENTRATION28_UBUNTU_O0_ORIGINAL_RAW_V1']),
                  'root-concentration28-O2':(15495677853,EXPECTED['ROOT_CONCENTRATION28_UBUNTU_O2_ORIGINAL_RAW_V1'])}
        assert official['total_count']==len(official['artifacts'])==2
        for a in official['artifacts']:
            identifier,digest=expected[a['name']];assert a['id']==identifier and a['digest']=='sha256:'+digest and a['workflow_run']['id']==46663338002
        for opt,identifier,digest in [('O0',15496211950,'d902d577e72368d15e7ca33a9a588b640183d83bcd620c85b43c806166f80baf'),
                                      ('O2',15495886724,'b9ffe311a6f0e4672b43326f91202b103d377293d65a3f782314c348d8f9587d')]:
            raw=custody.read(f'CI/INITIAL_{opt}_ARTIFACT_{identifier}_ORIGINAL.zip');assert SHA(raw)==digest
            with zipfile.ZipFile(io.BytesIO(raw)) as failed:
                assert failed.namelist()==['actual-selection.json'] and failed.read('actual-selection.json')==b''
        failed_reader=json.loads(custody.read('CI/INDEPENDENT_SCIENCE_V1.json'))
        assert failed_reader['status']=='FAILED_INDEPENDENT_SCIENCE_NOT_QUALIFIED'
        original=zipfile.ZipFile(io.BytesIO(original_research))
        units=json.loads(original.read('block-E-v2/RESULT.json'))
        assert units['status']=='LOCALIZED_ORIGINAL_ROOT_DENSITY_UNITS_DEFECT_COMPONENT_CONFIRMED_CORRECTED_REFERENCE_PASSES_ONLY_COMPONENT'
        assert units['original_O0_O2_components_identical'] and units['corrected_O0_O2_components_identical']
        for opt in ['O0','O2']:
            before,after=units['profiles']['original-'+opt],units['profiles']['corrected-reference-'+opt]
            assert [len(x['failed_units_oracle_nodes']) for x in before]==[0,40,80]
            assert all(not x['failed_units_oracle_nodes'] for x in after)
        return report_value(dict(status='INDEPENDENT_CURRENT_ROOT_REFERENCE_WHOLE_RAW_SOURCE_NATIVE_LEDGER_ORACLE_AND_OFFICIAL_CI_CUSTODY_PASS',
            Windows=current,Ubuntu_O0=o0,Ubuntu_O2=o2,Ubuntu_original_O0_O2_full_journals_exact=True,
            original_unit_defect_and_corrected_reference_separate=True,original_failed_preflight_and_reader_roles_retained=True,
            actual_primary_Ubuntu_days=2400,actual_Ubuntu_cold_days=12,actual_public_trial_days=24,
            earlier_corrected_Windows_400day_trajectories_inherited=6,compiler_executions=0,model_executions=0,
            whole_functional='PARTIAL_DENOMINATOR_UNKNOWN',whole_science='NOT_QUALIFIED',canonical_admission=False))
    finally:windows.close();custody.close()
