"""Independent original HTTP/provider/source/native-word reader, no model runs."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import subprocess
import zipfile
from read import assess
from retry_wrapper import render

ROOT=Path(__file__).resolve().parents[2]
SCI='93f342e84d21784d447e4fe643cb1c1c77c49c76'
BASE='5ca5a454483a906f0616bac389a0f50e91895a28'
RUN=48520386791
DATA='640cac33aae5aa543edebf39a6e396c4457535c0'
PROVIDER_PATH='integration/nomacro-science53/RAW/SCIENCE53_NATIVE_PROVIDERS_RAW_V1.zip'
PROVIDER_SHA='0d5cc1c601838e651a3db26910d07dd296f1b9afafb3287a14528f54cc45c1a8'
H=lambda b:hashlib.sha256(b).hexdigest()
norm=lambda b:b.replace(b'\r\n',b'\n')


def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)


def main(directory,output):
    assert not git('status','--porcelain')
    actual=git('rev-parse','HEAD').decode().strip()
    assert norm(Path(__file__).with_name('retry_wrapper.py').read_bytes())==git('show',SCI+':tests/nomacro_science54/retry_wrapper.py')
    assert norm(Path(__file__).with_name('read.py').read_bytes())==git('show',SCI+':tests/nomacro_science54/read.py')
    runs=json.loads((directory/'RUNS_FINAL_API.json').read_bytes())['workflow_runs']
    jobs=json.loads((directory/'JOBS_FINAL_API.json').read_bytes())['jobs']
    artifacts=json.loads((directory/'ARTIFACTS_API.json').read_bytes())['artifacts']
    assert len(runs)==1 and runs[0]['id']==RUN and runs[0]['status']=='completed' and runs[0]['conclusion']=='success'
    assert len(jobs)==4 and all(j['run_id']==RUN and j['status']=='completed' and j['conclusion']=='success' for j in jobs)
    assert len(artifacts)==4
    raw=git('show',DATA+':'+PROVIDER_PATH)
    assert H(raw)==PROVIDER_SHA
    provider=zipfile.ZipFile(io.BytesIO(raw))
    assert provider.testzip() is None
    inventory=json.loads(provider.read('MANIFEST.json'))['files']
    def old(name):
        row=inventory[name];b=provider.read(row['member'])
        assert len(b)==row['bytes'] and H(b)==row['sha256'],name
        return b
    source_names=git('diff','--name-only',BASE,SCI).decode().splitlines()
    assert all(n.startswith(('tests/nomacro_science54/','integration/nomacro-science54/')) or n=='.github/workflows/nomacro-science54.yml' for n in source_names)
    assert git('rev-parse',BASE+':src')==git('rev-parse',SCI+':src')
    rows=[];contexts=set()
    for artifact in artifacts:
        assert artifact['workflow_run']['id']==RUN and artifact['workflow_run']['head_sha']==SCI
        raw=(directory/(str(artifact['id'])+'.zip')).read_bytes()
        assert len(raw)==artifact['size_in_bytes'] and 'sha256:'+H(raw)==artifact['digest']
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            assert z.testzip() is None
            names={n for n in z.namelist() if not n.endswith('/')}
            snapshots={n.removeprefix('SOURCE_SNAPSHOT/') for n in names if n.startswith('SOURCE_SNAPSHOT/')}
            assert snapshots==set(source_names)
            for name in snapshots:
                assert z.read('SOURCE_SNAPSHOT/'+name)==git('show',SCI+':'+name),name
            source=json.loads(z.read('SOURCE.json'))
            build=json.loads(z.read('composition/BUILD.json'))
            result=json.loads(z.read('composition/RESULT.json'))
            assert source['actual_source']==build['actual_source']==build['actual_binary_source']==SCI
            assert result['actual_method_source']==result['actual_binary_source']==SCI
            assert source['baseline']==BASE and source['all_old_paths_literal']
            opt=source['optimization'];pin=source['compiler_sha256']
            assert opt==build['optimization']
            osname='windows-latest' if pin=='863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6' else 'ubuntu-latest'
            assert pin in ('863582f2ac4f4b8d6856ba89bbc6135c0c323538fa45c3f10b3b38e30c80eaa6','3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e')
            assert artifact['name']=='SCIENCE54-'+osname+'-'+opt
            assert any(j['name']=='qualification ('+osname+', '+opt+')' for j in jobs)
            assert (osname,opt) not in contexts;contexts.add((osname,opt))
            prefix=f'science53-original-native-provider-views-v1/{pin}/{opt}/'
            custody=json.loads(old(prefix+'CUSTODY.json'))
            assert json.loads(z.read('retained/CUSTODY.json'))==custody
            prepared_body=old(prefix+'provider/PREPARED.json');prepared=json.loads(prepared_body)
            assert H(prepared_body)==build['original_PREPARED_sha256']
            expected={n:p for n,p in prepared['provider_files'].items() if n.endswith(('.o','.mod','.a'))}
            assert build['inherited_provider_files']==expected
            for name,digest in expected.items():
                assert H(old(prefix+'provider/'+name))==digest,name
            original=old(prefix+'provider/build/swap-selected/headcalc.f90')
            assert H(original)==build['original_head_sha256']
            observed=z.read('composition/headcalc.f90')
            assert H(observed)==build['observed_head_sha256']
            hook=build['observation_hook'].encode()
            assert norm(observed).count(hook)==1 and norm(observed).replace(hook,b'',1)==norm(original)
            base=git('show',SCI+':tests/nomacro_science54/newton_wrapper.f90')
            caller,edits=render(base.decode())
            assert json.loads(json.dumps(edits))==build['retry_derivation_edits']
            assert z.read('composition/newton_wrapper.f90')==caller.encode()
            assert H(caller.encode())==build['wrapper_sha256']
            assert build['retry_observation_selected'] is True
            commands=build['executions']
            assert len(commands)==4 and all(c['exit_code']==0 for c in commands)
            assert [c['label'] for c in commands]==['compile-headcalc','compile-newton_wrapper','link','component']
            for c in commands[:2]:
                assert '-'+opt in c['argv'] and '-ffp-contract=off' in c['argv']
            basename=lambda p:PurePosixPath(p.replace('\\','/')).name
            link=commands[2]['argv']
            inherited=[basename(p) for p in link if '/retained/provider/build/swap-obj/' in p.replace('\\','/')]
            original_objects={PurePosixPath(n).name for n in expected if n.startswith('build/swap-obj/') and n.endswith('.o')}-{'headcalc.o'}
            assert len(inherited)==62 and set(inherited)==original_objects
            own=[basename(p) for p in link if '/composition/' in p.replace('\\','/') and p.endswith('.o')]
            assert sorted(own)==['headcalc.o','newton_wrapper.o']
            for name in build['original_input_inventory']:
                initial=git('show',SCI+':reference/swap-4.3.1/projects/1.hupselbrook/'+name)
                expected_input=norm(initial)
                if name=='swap.swp':
                    for a,b in [(b'SWCSV = 1',b'SWCSV = 0'),(b'TSTART = 2002-01-01',b'TSTART = 2004-01-01'),(b'SWIRFIX = 1',b'SWIRFIX = 0')]:
                        assert expected_input.count(a)==1
                        expected_input=expected_input.replace(a,b,1)
                assert norm(z.read('composition/case/'+name))==expected_input,name
            keys=('accepted-origin','dirty-trial','original-refusal','caller-restored','root-revalidated','revalidated-retry','clean-direct-origin','clean-direct-result')
            images={k:z.read('composition/case/'+k+'.bin') for k in keys}
            changes=assess({k:images[k]for k in keys[:5]},result)
            for name,body in images.items():
                assert result['snapshots'][name]==dict(bytes=len(body),sha256=H(body))
            assert images['clean-direct-origin']==images['accepted-origin']
            assert images['clean-direct-result']==images['revalidated-retry']!=images['accepted-origin']
            assert images['original-refusal']!=images['clean-direct-result']
            marker=z.read('composition/case/actual-refusal.txt').decode().split()
            assert marker[0]=='T' and int(marker[1])==2 and float(marker[2])==.01 and int(marker[3])==1
            marker=z.read('composition/case/actual-retry.txt').decode().split()
            assert marker[0]=='F' and 1<=int(marker[1])<=30 and float(marker[2])==.01/3 and int(marker[3])==30
            assert result['compiler_executions']==3 and result['real_Newton_attempts']==3
            rows.append(dict(artifact_id=artifact['id'],artifact_sha256=H(raw),artifact_bytes=len(raw),
                host=osname,optimization=opt,compiler_sha256=pin,original_objects_reused=62,
                all_original_member_and_current_source_bytes_read=True,
                actual_original_refusal=True,observed_image_bytes=3928,
                revalidation_origin_and_successful_retry_direct_exact=True,
                changes=changes,original_factor_three_timestep_reduction=True,
                accepted_model_intervals=0,accepted_model_days=0))
    assert contexts=={(o,p) for o in ('windows-latest','ubuntu-latest') for p in ('O0','O2')}
    report=dict(status='INDEPENDENT_NATIVE4_ORIGINAL_MICRO_OXYGEN_LOCAL_REFUSAL_REVALIDATION_AND_DIRECT_RETRY_PASS',
        actual_reader_source=actual,actual_reader_sha256=H(Path(__file__).read_bytes()),actual_science_source=SCI,original_run=RUN,
        contexts=rows,context_equality='Within each native compiler context; no cross-compiler bitwise equality claimed',
        source_ownership='Every older baseline path and original SRC literal; exact original compiler products and sole I/O head observer inverse verified',
        false_claim_control='Dirty refused images differ from successful clean results; assess also enforces unqualified global/private/public verdicts',
        public_guard_qualified=False,whole_private_rollback_qualified=False,
        all_private_cache_and_descriptor_state_observed=False,
        original_B1_numerical_defect_established=False,whole_SWAP_energy_qualified=False,
        historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,
        compiler_executions=0,model_executions=0,excluded_pair_actual_selections=0)
    output.write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print(report['status'],'contexts',len(rows),'model/compiler=0')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--directory',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();main(a.directory,a.output)
