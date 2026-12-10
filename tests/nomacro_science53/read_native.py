"""Read genuine original HTTP artifacts, source, objects and state independently."""
from pathlib import Path, PurePosixPath
import argparse
import hashlib
import io
import json
import subprocess
import zipfile
from read_retained import observe
from read_guard import restored
from guard_wrapper import render

ROOT = Path(__file__).resolve().parents[2]
SCI = '3619ffc0c54e6401984ae4ffdf1b133958e95ddd'
RUN = 48503857933
PROVIDER_DATA = '640cac33aae5aa543edebf39a6e396c4457535c0'
PROVIDER_PATH = 'integration/nomacro-science53/RAW/SCIENCE53_NATIVE_PROVIDERS_RAW_V1.zip'
PROVIDER_SHA = '0d5cc1c601838e651a3db26910d07dd296f1b9afafb3287a14528f54cc45c1a8'
BASE = 'ff7b049927e3fd0c542d8b4db1aa960f65a0c7af'
H = lambda b:hashlib.sha256(b).hexdigest()
norm = lambda b:b.replace(b'\r\n',b'\n')


def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)


def main(directory,output):
    api = json.loads((directory/'ARTIFACTS_API.json').read_bytes())['artifacts']
    jobs = json.loads((directory/'JOBS_FINAL_API.json').read_bytes())['jobs']
    run = json.loads((directory/'RUNS_FINAL_API.json').read_bytes())['workflow_runs']
    assert len(run)==1 and run[0]['id']==RUN
    assert run[0]['status']=='completed' and run[0]['conclusion']=='success'
    assert len(jobs)==4 and all(j['run_id']==RUN and j['status']=='completed'
                               and j['conclusion']=='success' for j in jobs)
    raw_provider = git('show',PROVIDER_DATA+':'+PROVIDER_PATH)
    assert H(raw_provider)==PROVIDER_SHA
    source_names = git('diff','--name-only',BASE,SCI).decode().splitlines()
    provider = zipfile.ZipFile(io.BytesIO(raw_provider))
    assert provider.testzip() is None
    inventory = json.loads(provider.read('MANIFEST.json'))['files']
    def old(name):
        pin = inventory[name];body = provider.read(pin['member'])
        assert len(body)==pin['bytes'] and H(body)==pin['sha256']
        return body
    results=[]
    for artifact in api:
        assert artifact['workflow_run']['head_sha']==SCI and artifact['workflow_run']['id']==RUN
        body=(directory/(str(artifact['id'])+'.zip')).read_bytes()
        assert len(body)==artifact['size_in_bytes'] and 'sha256:'+H(body)==artifact['digest']
        with zipfile.ZipFile(io.BytesIO(body)) as z:
            assert z.testzip() is None
            member_pins={n:dict(bytes=len(z.read(n)),sha256=H(z.read(n)))
                         for n in z.namelist() if not n.endswith('/')}
            snapshots=[n.removeprefix('SOURCE_SNAPSHOT/') for n in member_pins
                       if n.startswith('SOURCE_SNAPSHOT/')]
            assert set(snapshots)==set(source_names)
            for name in snapshots:
                assert z.read('SOURCE_SNAPSHOT/'+name)==git('show',SCI+':'+name),name
            source=json.loads(z.read('SOURCE.json'))
            b=json.loads(z.read('composition/BUILD.json'))
            producer=json.loads(z.read('RESULT.json'))
            assert source['actual_source']==b['actual_source']==b['actual_binary_source']==SCI
            assert producer['actual_method_source']==producer['actual_binary_source']==SCI
            assert source['boundary']['all_old_paths_literal']
            opt=source['optimization'];pin=source['compiler_sha256']
            assert opt==producer['optimization']==b['optimization']
            assert pin==producer['compiler_sha256']==b['compiler_sha256']
            prefix=f'science53-original-native-provider-views-v1/{pin}/{opt}/'
            custody=json.loads(old(prefix+'CUSTODY.json'))
            assert json.loads(z.read('retained/CUSTODY.json'))==custody
            prepared_body=old(prefix+'provider/PREPARED.json');prepared=json.loads(prepared_body)
            assert H(prepared_body)==b['original_PREPARED_sha256']
            expected={n:p for n,p in prepared['provider_files'].items() if n.endswith(('.o','.mod','.a'))}
            assert b['inherited_provider_files']==expected
            for name,digest in expected.items():
                assert H(old(prefix+'provider/'+name))==digest,name
            original_head=old(prefix+'provider/build/swap-selected/headcalc.f90')
            assert H(original_head)==b['original_headcalc_sha256']
            observed=z.read('composition/headcalc.f90')
            assert H(observed)==b['observed_headcalc_sha256']
            hook=b['observer_hook'].encode()
            assert observed.count(hook)==1
            assert norm(observed).replace(hook,b'',1)==norm(original_head)
            template=git('show',SCI+':tests/nomacro_science53/newton_wrapper.f90')
            caller,edits=render(template.decode())
            assert json.loads(json.dumps(edits))==b['guard_caller_derivation']
            assert z.read('composition/guard_wrapper.f90')==caller.encode()
            assert H(caller.encode())==b['wrapper_sha256']
            module=git('show',SCI+':app/soil_energy53/root_revalidation.f90')
            assert b['root_guard_sha256'] in [H(module),H(module.replace(b'\n',b'\r\n'))]
            commands=b['executions']
            assert len(commands)==5 and all(c['exit_code']==0 for c in commands)
            assert [c['label'] for c in commands]==['compile-root_revalidation','compile-headcalc',
                                                   'compile-guard_wrapper','link','component']
            for command in commands[:3]:
                assert '-'+opt in command['argv'] and '-ffp-contract=off' in command['argv']
            basename=lambda p:PurePosixPath(p.replace('\\','/')).name
            link=commands[3]['argv']
            inherited=[basename(p) for p in link if '/retained/provider/build/swap-obj/' in p.replace('\\','/')]
            expected_objects={PurePosixPath(n).name for n in expected
                              if n.startswith('build/swap-obj/') and n.endswith('.o')}-{'headcalc.o'}
            assert len(inherited)==62 and set(inherited)==expected_objects
            own=[basename(p) for p in link if '/composition/' in p.replace('\\','/') and p.endswith('.o')]
            assert sorted(own)==['guard_wrapper.o','headcalc.o','root_revalidation.o']
            assert producer['compiler_executions']==4 and producer['accepted_model_intervals']==producer['accepted_model_days']==0
            assert producer['actual_original_fldecdt'] and producer['actual_original_MaxIt']==1
            for name in b['original_input_inventory']:
                path='reference/swap-4.3.1/projects/1.hupselbrook/'+name
                original=git('show',SCI+':'+path)
                input_body=z.read('composition/case/'+name)
                if name=='swap.swp':
                    assert norm(input_body).count(b'SWCSV = 0')==1
                    input_body=norm(input_body).replace(b'SWCSV = 0',b'SWCSV = 1',1)
                assert norm(input_body)==norm(original),name
            images={name.removeprefix('composition/case/'):z.read(name) for name in member_pins
                    if name.startswith('composition/case/') and name.endswith('.bin')}
            diagnostic=observe({n:images[n] for n in ['accepted-origin.bin','dirty-trial.bin',
                'original-refusal.bin','caller-restored.bin','root-revalidated.bin']})
            restored(images)
            assert producer['actual_root_output_max_change']==diagnostic['max_root_vector_change_cm_day']
            assert z.read('composition/case/actual-refusal.txt').split()[0:2]==[b'T',b'2']
            exe=z.read('composition/newton-ownership.exe')
            host='Windows' if exe.startswith(b'MZ') else 'Ubuntu' if exe.startswith(b'\x7fELF') else None
            assert host and artifact['name']==f'SCIENCE53-{host.lower()}-latest-{opt}'
            results.append(dict(artifact_id=artifact['id'],artifact_name=artifact['name'],
                original_HTTP_bytes=len(body),original_HTTP_sha256=H(body),
                compiler_sha256=pin,optimization=opt,host=host,
                all_original_HTTP_member_pins=member_pins,
                actual_original_provider_HTTP_id=custody['original_HTTP_artifact_id'],
                all_source_snapshots_exact=True,all_62_linked_original_objects_exact=True,
                literal_original_head_numerical_body_after_observer_inverse=True,
                all_four_actual_compile_link_calls_exact=True,
                actual_dirty_original_refusal=diagnostic,
                root_guard_observed_image_exact=True,clean_direct_retry_exact=True,
                unsupported_policy_and_dirty_state_refusals_inert=True,
                retry_and_direct_sha256=H(images['guard-retry.bin']),
                successful_original_HeadCalc_calls=2,accepted_model_intervals=0))
    assert {(r['host'],r['optimization']) for r in results}=={
        (host,opt) for host in ['Windows','Ubuntu'] for opt in ['O0','O2']}
    report=dict(status='FOUR_GENUINE_NATIVE_ORIGINAL_FEDDES_ROOT_REVALIDATION_AND_CLEAN_DIRECT_RETRY_INDEPENDENTLY_READ_PASS',
        actual_scientific_actor=SCI,original_run_id=RUN,
        actual_reader_source=git('rev-parse','HEAD').decode().strip(),contexts=results,
        bounded_native_four_contexts_qualified=True,production_default_integrated=False,
        whole_private_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',
        actual_B1_heat_defect_established=False,downloaded_binaries_executed=False,
        bulk_extraction=False,compiler_executions=0,model_executions=0,
        unchanged_energy_campaigns_reexecuted=0,excluded_pair_actual_selections=0)
    output.write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(report['status'],'contexts=4, replay=0')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--directory',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();main(a.directory,a.output)
