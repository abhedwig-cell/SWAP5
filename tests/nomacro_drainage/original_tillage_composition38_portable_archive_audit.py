"""Independent actual Ubuntu texture/weighted/native source SDK artifact reader."""
from contextlib import ExitStack
from pathlib import Path
import argparse,ast,hashlib,io,json,subprocess,tarfile,time
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from ria12_temperature_routes_accepted_platform import AcceptedPlatform,STEM
from original_tillage_composition38_archive_audit import audit as windows,texture_original,texture_reference,build_audit
from original_tillage_hydraulic37_archive_audit import independent_equations
from original_tillage_hydraulic37_native_audit import native as previous_native
from original_tillage_composition38_native_audit import native,PHYSICAL
R=Path(__file__).resolve().parents[2]
SOURCE='c6a0a88a39f1f4cb049cf799b885a85cc5f0ae66'
RAW_SOURCE='0243c7bcac1323315ef05b34fd910caaa8bbae7d'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
EXPECTED={'O0':'215e773c97fed9eff77d89ed04747a73fe394adb6ac4fc46f24f50230ee8ec4a','O2':'190c9218618b5de625206f3274754511ce5f388c40cba416e4303960a148a669'}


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


def audit():
    win=windows();readers=[];baseline=[];joined=[];natives=[]
    test_paths=capsule_paths('tests/nomacro_drainage/controller_source_capsule.py')
    app_paths=capsule_paths('tests/nomacro_drainage/original_tillage_composition38_source_capsule.py',True)
    with ExitStack() as stack:
        proof=GitArchiveSource(R,RAW_SOURCE);sdk=Archive(proof,STEM,stack);win_raw=Archive(proof,'TILLAGE_COMPOSITION38_WINDOWS_RAW_V1',stack)
        prior=Archive(proof,'TILLAGE_HYDRAULIC37_WINDOWS_RAW_V1',stack)
        assert prior.record['sha256']=='0c4588e8847f26b52e9012bee5a109d39c024bc1fd1dc68dcc32c480ce1f98b7'
        for opt in ['O0','O2']:
            store=Archive(proof,'ORIGINAL_TILLAGE_COMPOSITION38_UBUNTU_'+opt+'_ORIGINAL_V1',stack)
            assert store.record['sha256']==EXPECTED[opt] and store.record['official_artifact']['digest']=='sha256:'+EXPECTED[opt]
            assert store.record['original_run']==46798088891 and store.record['actual_compiler_source']==SOURCE
            controllers=inventory(store,'controller-source',test_paths,1451)
            sources=inventory(store,'component-source',app_paths,32)
            for name in ['original_tillage_checkpoint.py','original_tillage_initial_checkpoint.py','original_tillage_workspace_checkpoint.py','original_tillage_matching_reference.py','original_tillage_water_reference.py','original_tillage_coupled_checkpoint.py','original_tillage_hydraulic_reference.py','original_tillage_texture_reference.py']:
                path='app/hybrid_water/'+name;assert sources[path]==git('show','HEAD:'+path)
            assert store.get('actual-workflow.yml')==git('show',SOURCE+':.github/workflows/nomacro-tillage-composition38-component.yml')
            selection=json.loads(store.get('actual-selection.json'))
            assert selection['status']=='SELECTED_NOT_QUALIFIED' and selection['group']=='tillage_composition38_component' and selection['candidate']=='2430a6a872d85da36864f3e2aef1c7b59a6c2d51'
            assert git('diff','--name-only',selection['candidate'],SOURCE).decode().splitlines()==['integration/f-ci/nomacro-complete01/TILLAGE_COMPOSITION38_PORTABLE_SELECTION_V1.json']
            platform=AcceptedPlatform(sdk,opt);prepared_raw=platform.get('original-provider/PREPARED.json');prepared=json.loads(prepared_raw)
            reuse=json.loads(store.get('original-reuse/RESULT.json'))
            assert reuse['actual_source']==SOURCE and reuse['compiler_executions']==reuse['model_executions']==0 and reuse['old_SOURCE_BUILD_or_path_fields_rewritten'] is False
            assert SHA(prepared_raw)==reuse['original_provider_record_sha256']
            for name,item in reuse['restored'].items():
                raw=platform.get(name);assert SHA(raw)==item['sha256'] and len(raw)==item['bytes']
            for kind,win_folder,exe,controller in [
                ('original-reader','texture-'+opt+'-v1','original-component','texture_witness'),
                ('reference-reader','texture-reference-'+opt+'-v2','original-component','texture_probe'),
                ('original-weighted','weighted-'+opt+'-v1','hydraulic-reference','weighted_witness'),
                ('reference-process','process-'+opt+'-v1','hydraulic-reference','process_probe'),
                ('native','native-'+opt+'-v1','coupled-state','state_probe')]:
                root=kind+'-build/build/';report=json.loads(store.get(kind+'-observations/RESULT.json'))
                assert report['actual_source']==SOURCE and report['physical_model_days']==report['dynamic_SWAP_calls']==0 and report['compiler_executions']==2 and report['link_executions']==1
                logroot=kind+'-observations/' if kind in ['original-weighted','reference-process'] else root
                build=build_audit(store,root,logroot,exe,SOURCE,prepared,opt)
                source_path='tests/nomacro_drainage/original_tillage_composition38_'+controller+'.py';assert SHA(controllers[source_path])==report['controller_sha256']
                windows_root='builds/tillage-composition38-'+win_folder+'/build/'
                module='swap_base.f90' if kind=='original-reader' else 'tillage.f90'
                assert store.get(root+module)==win_raw.get(windows_root+module) and store.get(root+'driver.f90')==win_raw.get(windows_root+'driver.f90')
                compiler=report['actual_compiler_sha256'] if kind=='native' else report['compiler_sha256']
                provider=report['original_provider_record_sha256'] if kind=='native' else report['provider_sha256']
                assert compiler==prepared['toolchain']['gfortran']['sha256']=='3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e' and provider==SHA(prepared_raw)
                if kind in ['original-reader','reference-reader']:
                    assert report['selected_optimizations']==[opt] and len(report['contexts'])==1
                    output=store.get(root+build['commands'][-1]['stdout'])
                    parsed=texture_original(output) if kind=='original-reader' else texture_reference(output);parsed.update(optimization=opt,actual_source=SOURCE,variant=kind);readers.append(parsed)
                    for name,digest in prepared['inputs']['HYBRID_GRASSGROWTH_WATER'].items():assert SHA(store.get(kind+'-build/original-input-initialization/'+name))==digest
                elif kind in ['original-weighted','reference-process']:
                    assert report['optimization']==opt and len(report['contexts'])==6
                    for command in build['commands']:
                        if command['kind']!='original_initialization':continue
                        model=int(command['command'][-1]);parsed=independent_equations(store.get(logroot+command['stdout']),model);parsed.update(optimization=opt,actual_source=SOURCE)
                        (baseline if kind=='original-weighted' else joined).append(parsed)
                        work=kind+'-build/density-'+command['command'][-2]+'-model-'+str(model)+'/'
                        for name,digest in prepared['inputs']['HYBRID_GRASSGROWTH_WATER'].items():assert SHA(store.get(work+name))==digest
                    if kind=='reference-process':assert report['physical_source_sha256']==PHYSICAL
                    else:assert report['physical_source_sha256']=='c8839775060a8f77caff3bf8351f3797c44f1dc000cc71e411106bd19d8b85ce'
                else:
                    assert report['texture_reference_source_sha256']==PHYSICAL and report['selected_optimizations']==[opt] and len(report['contexts'])==6
                    assert (report['warm_executions'],report['cold_executions'],report['native_negative_executions'],report['original_initialization_calls'])==(6,6,72,84) and len(build['commands'])==87
                    for item in report['contexts']:
                        phase,model=item['phase'],item['model'];label=str(phase)+'-'+str(model);raw=store.get(root+label+'.bin');parsed=native(raw,phase,model)
                        assert SHA(raw)==item['native_sha256'] and raw==store.get(root+label+'.bin.cold.bin')
                        assert item['restore_refusals']==8 and len(item['native_refusals'])==11 and item['all_owned_fields_overwritten_then_restored']
                        for mode in ['warm','cold']:
                            for name,digest in prepared['inputs']['HYBRID_GRASSGROWTH_WATER'].items():assert SHA(store.get('native-build/contexts/'+label+'-'+mode+'/'+name))==digest
                        for role,digest in item['native_refusals'].items():
                            assert SHA(store.get(root+label+'-'+role+'.bin'))==digest
                            commands=[c for c in build['commands'] if c['kind']=='native_negative' and c['command'][1:4]==[str(phase),str(model),'cold_reject'] and c['command'][-1].endswith(label+'-'+role+'.bin')]
                            assert len(commands)==1 and b'COUPLED_NATIVE_REFUSAL_NO_HOST_OR_PRIVATE_MUTATION' in store.get(root+commands[0]['stdout'])
                        previous=store.get(root+label+'-previous-reference.bin');previous_native(previous,phase,model)
                        assert previous==prior.get('builds/tillage-hydraulic37-native-O0-v1/build/'+label+'.bin') and SHA(previous)==item['foreign_previous_reference_sha256']
                        assert item['foreign_previous_reference_actual_source']=='89cac208f116b64ec26135f8cfd70c780eea75d9' and item['foreign_previous_reference_refusals']==1
                        commands=[c for c in build['commands'] if c['kind']=='native_negative' and c['command'][-1].endswith(label+'-previous-reference.bin')]
                        assert len(commands)==1 and b'COUPLED_NATIVE_REFUSAL_NO_HOST_OR_PRIVATE_MUTATION' in store.get(root+commands[0]['stdout'])
                        parsed.update(optimization=opt,actual_source=SOURCE,own_fresh_cold_exact=True,genuine_previous_reference_refused=True,actual_Windows_Ubuntu_compiled_source_and_driver_exact=True,actual_Windows_Ubuntu_native_bytes_equal=raw==win_raw.get(windows_root+label+'.bin'));natives.append(parsed)
            for name in store.names:store.get(name)
    assert len(readers)==4 and len(baseline)==len(joined)==len(natives)==12
    return dict(status='INDEPENDENT_WINDOWS_UBUNTU_ORIGINAL_TEXTURE_DEPENDENCY_WEIGHTED_POSITIVES_MODEL2_READER_DOMAIN_PROCESS_AND_NATIVE_COMPONENTS_PASS',actual_archive_source=RAW_SOURCE,actual_Ubuntu_source=SOURCE,Windows=win,Ubuntu_reader=readers,Ubuntu_original_weighted=baseline,Ubuntu_joined_process=joined,Ubuntu_native=natives,actual_model_reader_contexts_all_platforms=12,actual_domain_controls_all_platforms=28,actual_original_weighted_positive_contexts_all_platforms=24,actual_joined_density_water_contexts_all_platforms=24,actual_fresh_native_cold_contexts_all_platforms=24,actual_native_mutant_refusals_all_platforms=264,actual_restore_refusals_all_platforms=192,actual_genuine_previous_native_refusals_all_platforms=24,old_SOURCE_BUILD_or_native_bytes_rebound=False,compiler_executions=0,model_executions=0,active_SWTILL_admitted=False,functional_completeness='PARTIAL_DENOMINATOR_UNKNOWN',scientific_equivalence='NOT_QUALIFIED')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();started=time.monotonic();q=audit();q['read_only_audit_seconds']=time.monotonic()-started;q['actual_verifier_source_sha256']=SHA(Path(__file__).read_bytes())
    with a.output.open('x',encoding='utf8') as f:json.dump(q,f,indent=2);f.write('\n')
    print(q['status'])

