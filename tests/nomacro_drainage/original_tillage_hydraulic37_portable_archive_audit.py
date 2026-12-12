"""Independent original Ubuntu artifact, source, SDK and hydraulic/native audit."""
from contextlib import ExitStack
from pathlib import Path
import argparse,ast,hashlib,io,json,subprocess,tarfile,time
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from ria12_temperature_routes_accepted_platform import AcceptedPlatform,STEM
from original_tillage_hydraulic37_archive_audit import audit as windows,independent_equations,inverse_diagnostic
from original_tillage_hydraulic37_native_audit import native,PHYSICAL
R=Path(__file__).resolve().parents[2]
SOURCE='5b04c7cb7e62cfe839702614f19d2991587cc16a'
RAW_SOURCE='51617779c200bb4c0b05eb3c282fbdc0d65a22f1'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)
EXPECTED={'O0':'b810a75c38362f6f79750f5c9244c54e6550c71d98331788da78729b72cbd141','O2':'c81143a526ac6536a21d99e685d6082979b2b407a2f6db78aa0fdd8781303959'}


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
    win=windows();results=[];densities=[];original_failures=[]
    test_paths=capsule_paths('tests/nomacro_drainage/controller_source_capsule.py')
    app_paths=capsule_paths('tests/nomacro_drainage/original_tillage_hydraulic37_source_capsule.py',True)
    with ExitStack() as stack:
        proof=GitArchiveSource(R,RAW_SOURCE);sdk=Archive(proof,STEM,stack)
        win_raw=Archive(proof,'TILLAGE_HYDRAULIC37_WINDOWS_RAW_V1',stack)
        for opt in ['O0','O2']:
            store=Archive(proof,'ORIGINAL_TILLAGE_HYDRAULIC37_UBUNTU_'+opt+'_ORIGINAL_V1',stack)
            assert store.record['sha256']==EXPECTED[opt] and store.record['official_artifact']['digest']=='sha256:'+EXPECTED[opt]
            assert store.record['original_run']==46788923857 and store.record['actual_compiler_source']==SOURCE
            controllers=inventory(store,'controller-source',test_paths,1440)
            sources=inventory(store,'coupled-source',app_paths,25)
            for name in ['original_tillage_checkpoint.py','original_tillage_initial_checkpoint.py','original_tillage_workspace_checkpoint.py','original_tillage_matching_reference.py','original_tillage_water_reference.py','original_tillage_coupled_checkpoint.py','original_tillage_hydraulic_reference.py']:
                path='app/hybrid_water/'+name;assert sources[path]==git('show','HEAD:'+path)
            assert store.get('actual-workflow.yml')==git('show',SOURCE+':.github/workflows/nomacro-tillage-hydraulic37-component.yml')
            selection=json.loads(store.get('actual-selection.json'))
            assert selection['status']=='SELECTED_NOT_QUALIFIED' and selection['group']=='tillage_hydraulic37_component'
            assert selection['candidate']=='4f2ccef2525e8dcdd07a06361095d29abc33124c'
            assert git('diff','--name-only',selection['candidate'],SOURCE).decode().splitlines()==['integration/f-ci/nomacro-complete01/TILLAGE_HYDRAULIC37_PORTABLE_SELECTION_V1.json']
            platform=AcceptedPlatform(sdk,opt);prepared_raw=platform.get('original-provider/PREPARED.json');prepared=json.loads(prepared_raw)
            reuse=json.loads(store.get('original-reuse/RESULT.json'))
            assert reuse['actual_source']==SOURCE and reuse['compiler_executions']==reuse['model_executions']==0 and reuse['old_SOURCE_BUILD_or_path_fields_rewritten'] is False
            assert SHA(prepared_raw)==reuse['original_provider_record_sha256']
            for name,item in reuse['restored'].items():
                raw=platform.get(name);assert SHA(raw)==item['sha256'] and len(raw)==item['bytes']
            for kind in ['original','reference','coupled']:
                report=json.loads(store.get(kind+'-observations/RESULT.json'));assert report['actual_source']==SOURCE
                assert report['physical_model_days']==report['dynamic_SWAP_calls']==0 and report['compiler_executions']==2 and report['link_executions']==1
                root=kind+'-build/build/';build=json.loads(store.get(root+'BUILD.json'));assert build['actual_source']==SOURCE
                exe={'original':'original-component','reference':'hydraulic-reference','coupled':'coupled-state'}[kind]
                assert SHA(store.get(root+exe))==build['executable_sha256']
                log_root='reference-observations/' if kind=='reference' else root
                for command in build['commands']:
                    assert command['returncode']==0 and not store.get(log_root+command['stderr'])
                    store.get(log_root+command['stdout'])
                    if command['kind']=='compiler':assert all(flag in command['command'] for flag in ['-'+opt,'-fcheck=all','-ffp-contract=off','-march=x86-64','-mtune=generic'])
                for name,digest in build['original_linked_objects'].items():assert SHA(platform.get('original-provider/build/swap-obj/'+name))==digest
                windows_root='builds/tillage-hydraulic37-'+{'original':'original-'+opt+'-v1','reference':'composition-'+opt+'-v2','coupled':'native-'+opt+'-v1'}[kind]+'/build/'
                assert store.get(root+'tillage.f90')==win_raw.get(windows_root+'tillage.f90') and store.get(root+'driver.f90')==win_raw.get(windows_root+'driver.f90')
                controller='tests/nomacro_drainage/original_tillage_hydraulic37_'+{'original':'discovery','reference':'probe','coupled':'state_probe'}[kind]+'.py'
                assert SHA(controllers[controller])==report['controller_sha256']
                if kind=='original':
                    assert report['variant']=='original' and report['selected_optimizations']==[opt] and len(report['contexts'])==1
                    assert inverse_diagnostic(store.get(root+'tillage.f90'),'hybrid_tillage_hydraulic_cache_witness')==sources['reference/swap-4.3.1/patches/NOMACRO-TILLAGE-MATCHING-READS-01/original-tillage.f90']
                    output=store.get(root+build['commands'][-1]['stdout'])
                    rows=[list(map(float,line.split()[1:])) for line in output.decode().splitlines() if line.startswith('TILLAGE_HYDRAULIC_WITNESS ')];assert len(rows)==1
                    assert rows[0][0]>0 and rows[0][1]>0 and rows[0][2]!=rows[0][3] and b'NO_DYNAMIC_SWAP_TASK_OR_MODEL_PERIOD_EXECUTED' in output
                    original_failures.append(dict(optimization=opt,actual_source=SOURCE,original_cache_alias_defect=rows[0]))
                    for name,digest in prepared['inputs']['HYBRID_GRASSGROWTH_WATER'].items():assert SHA(store.get('original-build/original-input-initialization/'+name))==digest
                elif kind=='reference':
                    assert report['physical_source_sha256']==PHYSICAL and len(report['contexts'])==6
                    assert report['provider_sha256']==SHA(prepared_raw) and report['optimization']==opt
                    assert report['compiler_sha256']==prepared['toolchain']['gfortran']['sha256']=='3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e'
                    for command in build['commands']:
                        if command['kind']!='original_initialization':continue
                        model=int(command['command'][-1]);output=store.get(log_root+command['stdout'])
                        densities.append(dict(optimization=opt,actual_source=SOURCE,**independent_equations(output,model)))
                        work='reference-build/density-'+command['command'][-2]+'-model-'+str(model)+'/'
                        for name,digest in prepared['inputs']['HYBRID_GRASSGROWTH_WATER'].items():assert SHA(store.get(work+name))==digest
                else:
                    assert report['hydraulic_reference_source_sha256']==PHYSICAL and report['selected_optimizations']==[opt] and len(report['contexts'])==6
                    assert report['original_provider_record_sha256']==SHA(prepared_raw)
                    assert report['actual_compiler_sha256']==prepared['toolchain']['gfortran']['sha256']=='3f4cea0ce047346e79e904b35102352fd6021cfd9795458e3115480a02ba1d0e'
                    assert (report['warm_executions'],report['cold_executions'],report['native_negative_executions'],report['original_initialization_calls'])==(6,6,66,78)
                    for item in report['contexts']:
                        phase,model=item['phase'],item['model'];label=str(phase)+'-'+str(model);raw=store.get(root+label+'.bin');parsed=native(raw,phase,model)
                        assert SHA(raw)==item['native_sha256'] and raw==store.get(root+label+'.bin.cold.bin')
                        assert item['restore_refusals']==8 and len(item['native_refusals'])==11 and item['all_owned_fields_overwritten_then_restored']
                        for mode in ['warm','cold']:
                            for name,digest in prepared['inputs']['HYBRID_GRASSGROWTH_WATER'].items():assert SHA(store.get('coupled-build/contexts/'+label+'-'+mode+'/'+name))==digest
                        for role,digest in item['native_refusals'].items():
                            assert SHA(store.get(root+label+'-'+role+'.bin'))==digest
                            commands=[c for c in build['commands'] if c['kind']=='native_negative' and c['command'][1:4]==[str(phase),str(model),'cold_reject'] and c['command'][-1].endswith(label+'-'+role+'.bin')]
                            assert len(commands)==1 and b'COUPLED_NATIVE_REFUSAL_NO_HOST_OR_PRIVATE_MUTATION' in store.get(root+commands[0]['stdout'])
                        parsed.update(optimization=opt,actual_source=SOURCE,own_fresh_cold_exact=True,actual_Windows_Ubuntu_compiled_source_and_driver_exact=True,actual_Windows_Ubuntu_native_bytes_equal=raw==win_raw.get(windows_root+label+'.bin'));results.append(parsed)
            for name in store.names:store.get(name)
    assert len(densities)==len(results)==12 and len(original_failures)==2
    return dict(status='INDEPENDENT_WINDOWS_UBUNTU_ORIGINAL_SOURCE_SDK_DENSITY_HYDRAULIC_CONSERVATIVE_WATER_COUPLED_NATIVE_COMPONENTS_PASS',actual_archive_source=RAW_SOURCE,actual_Ubuntu_source=SOURCE,Windows=win,Ubuntu_native=results,Ubuntu_density_water=densities,Ubuntu_original_defects=original_failures,actual_density_water_contexts_all_platforms=24,actual_fresh_native_cold_contexts_all_platforms=24,actual_native_refusals_all_platforms=264,actual_restore_refusals_all_platforms=192,old_SOURCE_BUILD_or_native_bytes_rebound=False,compiler_executions=0,model_executions=0,active_SWTILL_admitted=False,functional_completeness='PARTIAL_DENOMINATOR_UNKNOWN',scientific_equivalence='NOT_QUALIFIED')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();started=time.monotonic();q=audit();q['read_only_audit_seconds']=time.monotonic()-started;q['actual_verifier_source_sha256']=SHA(Path(__file__).read_bytes())
    with a.output.open('x',encoding='utf8') as f:json.dump(q,f,indent=2);f.write('\n')
    print(q['status'])

