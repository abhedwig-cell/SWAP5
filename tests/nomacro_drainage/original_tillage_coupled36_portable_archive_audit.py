"""Read exact official Ubuntu artifacts, actual SDK/source and native controls."""
from contextlib import ExitStack
from pathlib import Path
import argparse,ast,hashlib,io,json,subprocess,tarfile,time
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from ria12_temperature_routes_accepted_platform import AcceptedPlatform,STEM
from original_tillage_coupled36_archive_audit import windows,native,PHYSICAL
from original_tillage_water_archive_audit import audit as water_windows,physical_inverse
R=Path(__file__).resolve().parents[2]
SOURCE='9eb2ab4bdb3710abe235a2e4a674fcfb83ff6b16'
RAW_SOURCE='9514cd3f9812599f6d93e2fcca2cdef471ce3c05'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
EXPECTED={'O0':'1125420a0e5113126d160a8eabbf6731d76c6ebdd0e2e30b604473b656f68b03','O2':'6e258ee797bd4a0d7bdced8b65778142f610d795bca83927eae55bdc8043b2c9'}


def capsule_paths(path,attribute=False):
    tree=ast.parse(git('show',SOURCE+':'+path).decode())
    values=[]
    for node in tree.body:
        if not isinstance(node,ast.Assign):continue
        for target in node.targets:
            if (isinstance(target,ast.Attribute) and target.attr=='PATHS') if attribute else (isinstance(target,ast.Name) and target.id=='PATHS'):
                values.append(ast.literal_eval(node.value))
    assert len(values)==1
    return values[0]


def inventory(store,stem,paths,expected_count):
    raw=store.get(stem+'.tar');q=json.loads(store.get(stem+'.json'))
    assert q['producer_head']==SOURCE and q['model_executions']==0 and SHA(raw)==q['sha256'] and len(raw)==q['bytes']
    entries={}
    for row in git('ls-tree','-r','-z',SOURCE,'--',*paths).split(b'\0'):
        if row:
            header,path=row.split(b'\t',1);mode,kind,blob=header.decode().split()
            assert mode!='120000' and kind=='blob';entries[path.decode()]=blob
    # Read the same exact Git blobs in one bounded process, retaining the
    # byte-for-byte comparison without thousands of serial Git launches.
    identifiers=list(dict.fromkeys(entries.values()))
    raw_git=subprocess.check_output(['git','cat-file','--batch'],cwd=R,input=('\n'.join(identifiers)+'\n').encode())
    at=0;blobs={}
    for expected in identifiers:
        end=raw_git.index(b'\n',at);header=raw_git[at:end].decode().split()
        assert len(header)==3 and header[:2]==[expected,'blob']
        size=int(header[2]);assert size>=0
        at=end+1;data=raw_git[at:at+size];at+=size
        assert len(data)==size and raw_git[at:at+1]==b'\n';at+=1
        assert hashlib.sha1(b'blob '+str(size).encode()+b'\0'+data).hexdigest()==expected
        blobs[expected]=data
    assert at==len(raw_git)
    contents={}
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        assert len(tar.getnames())==len(set(tar.getnames()))==len(q['members'])==len(entries)==expected_count
        assert set(tar.getnames())==set(entries)==set(q['members'])
        for name,item in q['members'].items():
            member=tar.getmember(name);assert member.isfile()
            data=tar.extractfile(member).read();assert SHA(data)==item['sha256'] and len(data)==item['bytes']
            assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==item['git_blob']==entries[name]
            assert data==blobs[entries[name]]
            contents[name]=data
    return contents


def audit(provider=None):
    win=windows();results=[];water_results=[]
    test_paths=capsule_paths('tests/nomacro_drainage/controller_source_capsule.py')
    app_paths=capsule_paths('tests/nomacro_drainage/original_tillage_coupled36_source_capsule.py',True)
    with ExitStack() as stack:
        proof=GitArchiveSource(R,RAW_SOURCE)
        sdk=Archive(proof,STEM,stack)
        win_state=Archive(proof,'TILLAGE_COUPLED36_STATE_WINDOWS_RAW_V1',stack)
        win_water=Archive(proof,'TILLAGE_COUPLED36_COMPONENT_DISCOVERY_WINDOWS_RAW_V1',stack)
        # This is the actual preserved PREPARED byte record, not a rewritten
        # provider/BUILD or an execution of an old owner on the current HEAD.
        water=water_windows(provider if provider is not None else win_state.view('original-provider'))
        for opt in ['O0','O2']:
            store=Archive(proof,'ORIGINAL_TILLAGE_COUPLED36_UBUNTU_'+opt+'_ORIGINAL_V1',stack)
            assert store.record['sha256']==EXPECTED[opt] and store.record['official_artifact']['digest']=='sha256:'+EXPECTED[opt]
            assert store.record['original_run']==46778834733 and store.record['actual_compiler_source']==SOURCE
            controllers=inventory(store,'controller-source',test_paths,1432)
            sources=inventory(store,'coupled-source',app_paths,18)
            for name in ['original_tillage_checkpoint.py','original_tillage_initial_checkpoint.py','original_tillage_workspace_checkpoint.py','original_tillage_matching_reference.py','original_tillage_water_reference.py','original_tillage_coupled_checkpoint.py']:
                path='app/hybrid_water/'+name
                assert sources[path]==git('show','f22a4d540669d94694f1f251ec0ca606c43d2c1f:'+path)==git('show','HEAD:'+path)
            assert store.get('actual-workflow.yml')==git('show',SOURCE+':.github/workflows/nomacro-tillage-coupled36-component.yml')
            selection=json.loads(store.get('actual-selection.json'))
            assert selection['status']=='SELECTED_NOT_QUALIFIED' and selection['group']=='tillage_coupled36_component'
            assert selection['candidate']=='de3bf653bb98d910b583cd1b8a9bf51c346076a9'
            assert git('diff','--name-only',selection['candidate'],SOURCE).decode().splitlines()==['integration/f-ci/nomacro-complete01/TILLAGE_COUPLED36_PORTABLE_SELECTION_V1.json']
            original=AcceptedPlatform(sdk,opt);prepared_raw=original.get('original-provider/PREPARED.json');prepared=json.loads(prepared_raw)
            reuse=json.loads(store.get('original-reuse/RESULT.json'))
            assert reuse['actual_source']==SOURCE and reuse['compiler_executions']==reuse['model_executions']==0
            assert reuse['old_SOURCE_BUILD_or_path_fields_rewritten'] is False
            assert SHA(prepared_raw)==reuse['original_provider_record_sha256']
            for name,item in reuse['restored'].items():
                data=original.get(name);assert SHA(data)==item['sha256'] and len(data)==item['bytes']
            for kind,variant in [('original','original'),('reference','water-reference'),('coupled',None)]:
                report=json.loads(store.get(kind+'-observations/RESULT.json'))
                assert report['actual_source']==SOURCE and report['selected_optimizations']==[opt]
                assert report['dynamic_SWAP_calls']==report['physical_model_days']==0
                assert report['compiler_executions']==2 and report['link_executions']==1
                root=kind+'-build/build/';build=json.loads(store.get(root+'BUILD.json'))
                assert build['actual_source']==SOURCE
                exe='coupled-state' if kind=='coupled' else 'original-component'
                assert SHA(store.get(root+exe))==build['executable_sha256']
                for name,digest in build['original_linked_objects'].items():
                    assert SHA(original.get('original-provider/build/swap-obj/'+name))==digest
                for command in build['commands']:
                    assert command['returncode']==0 and not store.get(root+command['stderr'])
                    store.get(root+command['stdout'])
                    if command['kind']=='compiler':assert all(flag in command['command'] for flag in ['-'+opt,'-fcheck=all','-ffp-contract=off','-march=x86-64','-mtune=generic'])
                if kind!='coupled':
                    assert report['variant']==variant and len(report['contexts'])==3 and report['original_initialization_calls']==1
                    windows_root='builds/tillage-coupled36-'+variant+'-'+opt+'-v3/build/'
                    assert store.get(root+'tillage.f90')==win_water.get(windows_root+'tillage.f90')
                    assert store.get(root+'driver.f90')==win_water.get(windows_root+'driver.f90')
                    fixture='reference/swap-4.3.1/patches/'+('NOMACRO-TILLAGE-MATCHING-READS-01/original-tillage.f90' if kind=='original' else 'NOMACRO-TILLAGE-WATER-01/reference-tillage.f90')
                    assert physical_inverse(store.get(root+'tillage.f90'))==sources[fixture]
                    for name,digest in prepared['inputs']['HYBRID_GRASSGROWTH_WATER'].items():
                        assert SHA(store.get(kind+'-build/original-input-initialization/'+name))==digest==report['authentic_inputs'][name]
                    lines=[v.split() for v in store.get(root+build['commands'][-1]['stdout']).decode().splitlines() if v.startswith('TILLAGE_POND_WITNESS')]
                    assert len(lines)==3
                    for line in lines:
                        role=int(line[1]);pond0,pond1,stock0,stock1,head_error,bounds=map(float,line[2:])
                        values=[v for v in report['contexts'] if v['role']==role];assert len(values)==1;v=values[0]
                        assert [v[k] for k in ['pond_before','pond_after','weighted_total_water_before','weighted_total_water_after','constitutive_water_residual','hydraulic_bounds_excess']]==[pond0,pond1,stock0,stock1,head_error,bounds]
                        if kind=='original':assert pond1<=0 and stock1<stock0
                        else:
                            assert pond1>=pond0==1 and abs(stock1-stock0)<1e-12 and head_error<1e-12 and bounds<=0
                            if role==1:assert pond0==pond1 and stock0==stock1
                            if role==3:assert pond1>pond0
                        assert v['positive_field_or_management_qualification'] is False
                        water_results.append(dict(optimization=opt,variant=variant,role=role,water_delta=stock1-stock0,pond_after=pond1))
                else:
                    assert report['original_provider_record_sha256']==SHA(prepared_raw)
                    assert report['actual_compiler_sha256']==prepared['toolchain']['gfortran']['sha256']=='3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e'
                    assert (report['warm_executions'],report['cold_executions'],report['native_negative_executions'],report['original_initialization_calls'])==(6,6,66,78)
                    assert len(report['contexts'])==6 and len(build['commands'])==81
                    windows_root='builds/tillage-coupled36-state-'+opt+'-v3/build/'
                    assert store.get(root+'tillage.f90')==win_state.get(windows_root+'tillage.f90')
                    assert store.get(root+'driver.f90')==win_state.get(windows_root+'driver.f90')
                    assert SHA(controllers['tests/nomacro_drainage/original_tillage_coupled36_state_probe.py'])==report['controller_sha256']
                    for item in report['contexts']:
                        phase,model=item['phase'],item['model'];label=str(phase)+'-'+str(model);data=store.get(root+label+'.bin');parsed=native(data,phase,model)
                        assert SHA(data)==item['native_sha256'] and data==store.get(root+label+'.bin.cold.bin')
                        assert item['restore_refusals']==8 and len(item['native_refusals'])==11
                        for mode in ['warm','cold']:
                            for name,digest in prepared['inputs']['HYBRID_GRASSGROWTH_WATER'].items():assert SHA(store.get('coupled-build/contexts/'+label+'-'+mode+'/'+name))==digest
                        for role,digest in item['native_refusals'].items():
                            assert SHA(store.get(root+label+'-'+role+'.bin'))==digest
                            commands=[v for v in build['commands'] if v['kind']=='native_negative' and v['command'][-1].endswith(label+'-'+role+'.bin')]
                            assert len(commands)==1 and b'COUPLED_NATIVE_REFUSAL_NO_HOST_OR_PRIVATE_MUTATION' in store.get(root+commands[0]['stdout'])
                        parsed.update(optimization=opt,actual_source=SOURCE,own_fresh_cold_exact=True,actual_Windows_Ubuntu_compiled_source_and_driver_exact=True,actual_Windows_Ubuntu_native_bytes_equal=data==win_state.get(windows_root+label+'.bin'))
                        results.append(parsed)
            for name in store.names:store.get(name)
    assert len(results)==12 and len(water_results)==12
    return dict(status='INDEPENDENT_WINDOWS_UBUNTU_ACTUAL_SOURCE_CAPSULE_SDK_ORIGINAL_FAILURE_CONSERVATIVE_WATER_COUPLED_NATIVE_COLD_CRC_AND_REFUSAL_COMPONENT_PASS',actual_archive_source=RAW_SOURCE,actual_Ubuntu_source=SOURCE,Windows_native=win,Windows_water=water,Ubuntu_native=results,Ubuntu_water=water_results,actual_reference_water_contexts_all_platforms=12,actual_fresh_native_cold_contexts_all_platforms=24,actual_native_refusals_all_platforms=264,actual_restore_refusals_all_platforms=192,old_SOURCE_BUILD_or_native_bytes_rebound=False,compiler_executions=0,model_executions=0,active_SWTILL_admitted=False,functional_completeness='PARTIAL_DENOMINATOR_UNKNOWN',scientific_equivalence='NOT_QUALIFIED')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--provider',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();started=time.monotonic();q=audit(a.provider)
    q['read_only_audit_seconds']=time.monotonic()-started
    q['actual_verifier_source_sha256']=SHA(Path(__file__).read_bytes())
    with a.output.open('x',encoding='utf8') as f:json.dump(q,f,indent=2);f.write('\n')
    print(q['status'])
