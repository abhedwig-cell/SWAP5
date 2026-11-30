"""Audit exact retained Windows and original Ubuntu scientific artifact bytes."""
import argparse,hashlib,io,json,subprocess,tarfile,zipfile
from contextlib import ExitStack
from pathlib import Path
from analytical_hydraulic_archives import Archive
from explicit_bottom9_archive_science import ReadView
from frost_boundary_git_archive import GitArchiveSource
from implicit_tabular_science import observe
R=Path(__file__).resolve().parents[2]
PRODUCER='549f165e478a6edb8c2cbc692042ab4429ed85f1'
SHA=lambda raw:hashlib.sha256(raw).hexdigest()
git=lambda *a:subprocess.check_output(['git',*a],cwd=R)
ARTIFACTS={'O0':'92ed53a35611574b25249111ebc28095ac1f607cebdb27e7b9f9757720dd10f4',
           'O2':'13864ee85395f712d7b2dbc8baf40278165f58921a97454b4e1b3e63d92649ae'}


def actual_sources(store,stack):
    expected={line.split('\t',1)[1]:line.split('\t',1)[0].split()[2]
              for line in git('ls-tree','-r',PRODUCER).decode().splitlines()}
    captured=json.loads(store.get('source/RESULT.json'));raw=store.get('source/actual-producer-source.zip')
    assert captured['producer_head']==PRODUCER and len(raw)==captured['bytes'] and SHA(raw)==captured['sha256']
    cap=stack.enter_context(zipfile.ZipFile(io.BytesIO(raw)))
    absent={name for name,item in captured['members'].items() if item.get('checkout')=='ABSENT'}
    assert all(name.startswith('reference/swap-4.3.1/') for name in absent)
    assert set(cap.namelist())==set(captured['members'])-absent
    def check(name,raw,item):
        assert len(raw)==item['bytes'] and SHA(raw)==item['sha256']
        assert item['git_blob']==expected[name]==hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
    for name,item in captured['members'].items():
        if name in absent:assert item==dict(git_blob=expected[name],checkout='ABSENT')
        else:check(name,cap.read(name),item)
    controller=json.loads(store.get('controller-source.json'));raw=store.get('controller-source.tar')
    assert controller['producer_head']==PRODUCER and len(raw)==controller['bytes'] and SHA(raw)==controller['sha256']
    tar=stack.enter_context(tarfile.open(fileobj=io.BytesIO(raw)))
    assert {member.name for member in tar.getmembers()}==set(controller['members'])
    for name,item in controller['members'].items():check(name,tar.extractfile(name).read(),item)
    workflow=git('show',PRODUCER+':.github/workflows/nomacro-implicit-tabular19-ubuntu.yml')
    assert store.get('actual-workflow.yml')==workflow
    assert store.get('actual-workflow-git-blob.txt').decode().strip()==expected['.github/workflows/nomacro-implicit-tabular19-ubuntu.yml']
    prepared=json.loads(store.get('provider-PREPARED.json'))
    for name,digest in prepared['provider_files'].items():
        if name.startswith('build/'):assert SHA(store.get('original-provider-build/'+name[6:]))==digest
    return cap,dict(actual_producer=PRODUCER,actual_source_members=len(cap.namelist()),
                    explicitly_absent_reference_members={name:expected[name] for name in sorted(absent)},
                    actual_controller_members=len(controller['members']),toolchain=prepared['toolchain'])


def native_controls(store,prefix,expected_build):
    q=json.loads(store.get(prefix+'/RESULT.json'))
    assert q['status']=='ACTUAL_IMPLICIT_TABULAR_NATIVE_OWN_POSITIVE_AND_REFUSALS_PASS_ZERO_MODEL_DAYS'
    assert q['genuine_own_positive_ready'] and len(q['refusals'])==19 and q['completed_model_days']==0
    assert q['actual_BUILD_sha256']==expected_build
    stdout=store.get(prefix+'/genuine-own-positive/donor.stdout')
    assert b'HYBRID_READY' in stdout and b'HYBRID_DAY_RETURN' not in stdout
    assert not store.get(prefix+'/genuine-own-positive/donor.stderr')
    for item in q['refusals']:
        folder=prefix+'/'+item['attack']
        assert SHA(store.get(folder+'/origin/macro.bin'))==item['mutant_sha256']
        assert b'HYBRID_READY' not in store.get(folder+'/donor.stdout')
        assert b'HYBRID_DAY_RETURN' not in store.get(folder+'/donor.stdout')
        assert b'ERROR STOP' in store.get(folder+'/donor.stderr')
    return dict(own_positive=True,compiled_refusals=19,completed_model_days=0,actual_BUILD_sha256=expected_build)


def audit(revision,platform):
    with ExitStack() as stack:
        retained=GitArchiveSource(R,revision)
        original=Archive(retained,'HISTORICAL_TABULAR_IMPLICIT_STATE19_ORIGINAL_COMPONENT_RAW_V1',stack)
        assert original.record['sha256']=='4de892d82da2ba1ef50bc0e91e89be58320deee36427b3eefff8e74c9f8e2cd3'
        original_mvg=original.get('original-source/MOD_MvG_functions.f90')
        assert SHA(original_mvg)=='a27252d216da65ce20ed3a173ade5404a0f31241ac87349edadb3b3ff9d63390'
        accepted=Archive(retained,'HISTORICAL_TSPACK_STATE18_WINDOWS_RAW_V1',stack)
        assert accepted.record['sha256']=='3318af531df5564c6437e6bc3b1ed9dcff8c781a31d9d417e64d052baa41bab7'
        expected_inputs=json.loads(accepted.get('observations/historical-tspack18-actual-projects-v1/SOURCE.json'))['actual_inputs']
        contexts=[];controls=[];pairs={};sources=[]
        for opt in ('O0','O2'):
            name=('HISTORICAL_TABULAR_IMPLICIT_STATE19_WINDOWS_RAW_V1' if platform=='Windows' else
                  'HISTORICAL_TABULAR_IMPLICIT_STATE19_FIRST_UBUNTU_'+opt+'_ORIGINAL_V1')
            store=Archive(retained,name,stack)
            assert store.record['sha256']==('e4988c4424c1cb8d5781243f6d70d33f4733bf827bf168d8f8053e0cd0f845a2' if platform=='Windows' else ARTIFACTS[opt])
            for member in store.names:store.get(member)
            cap=None
            if platform!='Windows':cap,identity=actual_sources(store,stack);sources.append(identity)
            input_root='observations/historical-tabular-implicit19-inputs-v1' if platform=='Windows' else 'inputs'
            inputs=ReadView(store,input_root)
            chemical_build=None
            for case in ('soil-tables','water-soil-tables'):
                for file,entry in expected_inputs[case].items():
                    before=accepted.get('observations/historical-tspack18-actual-projects-v1/'+case+'/'+file)
                    after=(inputs/case/file).read_bytes();assert SHA(before)==entry['sha256']
                    if file=='swap.swp':assert len(before)==len(after) and [(a,b) for a,b in zip(before,after) if a!=b]==[(ord('0'),ord('1'))]
                    else:assert before==after
                if platform=='Windows':
                    version='v2' if case=='soil-tables' else 'v1'
                    profile='observations/implicit-tabular19-full-'+case+'-'+opt+'-'+version
                    build=(('closure19-implicit-table-CDE-O0-v4' if opt=='O0' else 'closure19-implicit-table-CDE-O2-v1')
                           if case=='soil-tables' else 'closure19-implicit-table-full-water-'+opt+'-v1')
                    compiled=ReadView(store,'compiled/'+build+'/bundle')
                else:profile='current/'+case;compiled=ReadView(store,'compiled/'+case+'/bundle')
                if cap is not None:
                    meta=json.loads((compiled/'BUILD.json').read_text())
                    for file,digest in meta['identity']['kernel_sources']:assert SHA(cap.read(file))==digest
                    for group in ('donor_objects','donor_modules'):
                        for file,digest in meta['identity'][group].items():assert SHA(store.get('original-provider-build/swap-obj/'+file))==digest
                rows,result=observe(ReadView(store,profile),compiled,inputs/case,original_mvg)
                assert result['optimization']==opt
                if platform!='Windows':assert result['actual_binary_producer']==result['actual_trajectory_observer']==PRODUCER
                if case in pairs:assert pairs[case]==rows
                else:pairs[case]=rows
                contexts.append(result)
                if case=='soil-tables':chemical_build=result['actual_BUILD_sha256']
            controls.append(native_controls(store,('observations/implicit-tabular19-native-controls-'+opt+'-v1' if platform=='Windows' else 'native-controls'),chemical_build))
        return dict(status='FOUR_ORIGINAL_IMPLICIT_TABULAR_FULL_PERIODS_SIXTEEN_COMPLETE_COLD_WINDOWS_INDEPENDENT_ARCHIVE_PASS',
                    actual_archive_reader=revision,platform=platform,contexts=contexts,native_controls=controls,
                    actual_portable_source_custody=sources,primary_days=4384,exact_cold_windows=16,
                    actual_O0_O2_full_scientific_rows_exact=True,original_input_changes='SWKIMPL0to1 one byte each only',
                    canonical_admission=False,whole_completion='PARTIAL',whole_equivalence='NOT_QUALIFIED',
                    compiler_executions=0,model_executions=0)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--revision',required=True);p.add_argument('--platform',choices=['Windows','Ubuntu'],required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    q=audit(a.revision,a.platform)
    with a.output.open('x',encoding='utf8') as f:json.dump(q,f,indent=2);f.write('\n')
    print(q['status'],a.platform,q['primary_days'],q['exact_cold_windows'],flush=True)
