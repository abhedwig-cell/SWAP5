"""Independent original texture, weighted positives and corrected component custody."""
from contextlib import ExitStack
from pathlib import Path
import argparse,hashlib,json,subprocess,sys
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from original_tillage_hydraulic37_archive_audit import inverse_diagnostic,independent_equations
from original_tillage_hydraulic37_native_audit import native as previous_native
from original_tillage_composition38_native_audit import native,PHYSICAL
R=Path(__file__).resolve().parents[2]
RAW_SOURCE='ea2bffc108704533275c120a91db061386ff90aa'
ORIGINAL_SOURCE='1da25feb84cb233456ffc69a30c58d18fe18a357'
READER_SOURCE='b5ce42dd4933a5ebdc46e302cfc49738ea4c8322'
PROCESS_SOURCE='2d9db55791ce4c03d196df90607bd1b10ccc6be1'
PORTABLE_SOURCE='c6a0a88a39f1f4cb049cf799b885a85cc5f0ae66'
STEM='TILLAGE_COMPOSITION38_WINDOWS_RAW_V1'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)


def rows(raw,prefix):return [list(map(float,line.split()[1:])) for line in raw.decode().splitlines() if line.startswith(prefix+' ')]


def texture_original(raw):
    flags,=rows(raw,'TEXTURE_READER_FLAGS');silt,=rows(raw,'TEXTURE_EXPECTED_SILT');clay,=rows(raw,'TEXTURE_EXPECTED_CLAY')
    observed_silt,=rows(raw,'TEXTURE_ACTUAL_SILT');observed_clay,=rows(raw,'TEXTURE_ACTUAL_CLAY')
    assert flags==[0,1,1] and len(silt)==len(clay)==5 and all(0<=v<=1 for v in silt) and all(0<v<=1 for v in clay)
    assert observed_silt==[-12345]*5 and observed_clay==[-67890]*5 and b'NO_DYNAMIC_SWAP_TASK_OR_MODEL_PERIOD_EXECUTED' in raw
    return dict(authentic_silt=silt,authentic_clay=clay,actual_unread_silt=observed_silt,actual_unread_clay=observed_clay,role='ORIGINAL_READER_DEPENDENCY_WITNESS_NOT_ACTIVE_MANAGEMENT')


def texture_reference(raw):
    authentic,=rows(raw,'TILLAGE_TEXTURE_AUTHENTIC');contexts=rows(raw,'TILLAGE_TEXTURE_CONTEXT');domain,=rows(raw,'TILLAGE_TEXTURE_DOMAIN')
    assert len(authentic)==10 and len(contexts)==3 and domain==[1,0,0,0,1,1,1]
    for row in contexts:
        model=int(row[0]);assert model in [1,2,3] and len(row)==11
        assert row[1:]==(authentic if model==2 else [-12345]*5+[-67890]*5)
    assert b'NO_DYNAMIC_SWAP_TASK_OR_MODEL_PERIOD_EXECUTED' in raw
    return dict(model_reader_contexts=contexts,domain_outcomes=domain,only_model2_reads_authentic_texture=True,unaffected_deep_zero_clay_allowed=True,active_invalid_domains_refused=True)


def controller_digest(store,source,path,digest):
    raw=git('show',source+':'+path);assert store.get('source/'+source+'/'+path)==raw
    assert digest in (SHA(raw),SHA(raw.replace(b'\n',b'\r\n')))
    return dict(actual_source=source,git_blob_sha256=SHA(raw),observed_working_controller_sha256=digest,known_exact_git_text_spelling=True)


def build_audit(store,root,logroot,exe,source,prepared,opt):
    q=json.loads(store.get(root+'BUILD.json'));assert q['actual_source']==source and SHA(store.get(root+exe))==q['executable_sha256']
    for name,digest in q['original_linked_objects'].items():assert digest==prepared['provider_files']['build/swap-obj/'+name]
    for command in q['commands']:
        assert command['returncode']==0 and not store.get(logroot+command['stderr']);store.get(logroot+command['stdout'])
        if command['kind']=='compiler':assert all(flag in command['command'] for flag in ['-'+opt,'-fcheck=all','-ffp-contract=off','-march=x86-64','-mtune=generic'])
    return q


def audit():
    sys.path.insert(0,str(R/'app/hybrid_water'))
    import original_tillage_texture_reference as factory
    import original_tillage_composition38_texture_witness as original_reader
    import original_tillage_composition38_texture_probe as corrected_reader
    import original_tillage_composition38_weighted_witness as old_process
    import original_tillage_composition38_process_probe as process
    import original_tillage_composition38_state_probe as state
    original=git('show',ORIGINAL_SOURCE+':reference/swap-4.3.1/patches/NOMACRO-TILLAGE-MATCHING-READS-01/original-tillage.f90')
    corrected=factory.reference(original);assert SHA(corrected)==PHYSICAL
    inverse=corrected
    for old,new in reversed(factory.patches()):assert inverse.count(new)==1;inverse=inverse.replace(new,old,1)
    assert inverse==factory.hydraulic.reference(original)
    def weighted(raw):
        lo=raw.index(b'   subroutine Adapt_WC_H (TEST)\r\n');lo=raw.index(b'   case (2)\r\n',lo);hi=raw.index(b'   end select\r\n',lo);return raw[lo:hi]
    assert weighted(original)==weighted(corrected)
    for name in ['original_tillage_checkpoint.py','original_tillage_initial_checkpoint.py','original_tillage_workspace_checkpoint.py','original_tillage_matching_reference.py','original_tillage_water_reference.py','original_tillage_coupled_checkpoint.py','original_tillage_hydraulic_reference.py','original_tillage_texture_reference.py']:
        path='app/hybrid_water/'+name;assert git('show','HEAD:'+path)==git('show',PROCESS_SOURCE+':'+path)==git('show',PORTABLE_SOURCE+':'+path)
        assert (R/path).read_bytes().replace(b'\r\n',b'\n')==git('show',PROCESS_SOURCE+':'+path)
    reader_records=[];baseline=[];joined=[];natives=[];spellings=[]
    with ExitStack() as stack:
        store=Archive(GitArchiveSource(R,RAW_SOURCE),STEM,stack);assert store.record['sha256']=='f5215b3da91f12ea959d1fd5458b285b52c4a70971aa2cfe9a3072f5d98a5a9f'
        prior=Archive(GitArchiveSource(R,'28ea1dee6ed89f2dbb95ff00ce9d5a639c03a9e6'),'TILLAGE_HYDRAULIC37_WINDOWS_RAW_V1',stack)
        assert prior.record['sha256']=='0c4588e8847f26b52e9012bee5a109d39c024bc1fd1dc68dcc32c480ce1f98b7'
        prepared_raw=store.get('original-provider/PREPARED.json');assert SHA(prepared_raw)=='a2f529bc5d69c9e15bdda4c7aeb643a48685b50e10c2c1fce9eb639faf8a2da5';prepared=json.loads(prepared_raw)
        base=store.get('original-physical-source/swap_base.f90');assert SHA(base)=='572f5e99fba692f31a5dc30a7bd438628c1afec37edf5423b7e30a7f5ce40424'
        assert store.get('original-physical-source/tillage.f90')==original
        for opt in ['O0','O2']:
            for kind,source,folder,controller,module in [
                ('original',ORIGINAL_SOURCE,'texture-'+opt+'-v1',original_reader,base),
                ('reference',READER_SOURCE,'texture-reference-'+opt+'-v2',corrected_reader,corrected)]:
                root='builds/tillage-composition38-'+folder+'/build/'
                build=build_audit(store,root,root,'original-component.exe',source,prepared,opt)
                file='swap_base.f90' if kind=='original' else 'tillage.f90';raw=store.get(root+file)
                name='hybrid_original_texture_witness' if kind=='original' else 'hybrid_tillage_texture_component_witness'
                assert inverse_diagnostic(raw,name)==module and raw==controller.diagnostic(module,SHA(module))
                output=store.get(root+build['commands'][-1]['stdout'])
                parsed=texture_original(output) if kind=='original' else texture_reference(output);parsed.update(optimization=opt,actual_source=source,variant=kind);reader_records.append(parsed)
                obs='observations/tillage-composition38-'+('texture-windows-v1' if kind=='original' else 'texture-reference-windows-v2')+'/RESULT.json';q=json.loads(store.get(obs));assert q['actual_source']==source and q['dynamic_SWAP_calls']==q['physical_model_days']==0
                assert q['provider_sha256']==SHA(prepared_raw) and q['compiler_sha256']==prepared['toolchain']['gfortran']['sha256']=='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371'
                for name,digest in prepared['inputs']['HYBRID_GRASSGROWTH_WATER'].items():assert SHA(store.get('builds/tillage-composition38-'+folder+'/original-input-initialization/'+name))==digest
                path='tests/nomacro_drainage/original_tillage_composition38_'+('texture_witness' if kind=='original' else 'texture_probe')+'.py';spellings.append(controller_digest(store,source,path,q['controller_sha256']))
            for kind,source,controller,physical in [('weighted',ORIGINAL_SOURCE,old_process,factory.hydraulic.source(original)),('process',PROCESS_SOURCE,process,factory.source(original))]:
                root='builds/tillage-composition38-'+kind+'-'+opt+'-v1/';obs='observations/tillage-composition38-'+kind+'-windows-'+opt+'-v1/'
                q=json.loads(store.get(obs+'RESULT.json'));assert q['actual_source']==source and q['physical_model_days']==q['dynamic_SWAP_calls']==0 and len(q['contexts'])==6
                assert q['provider_sha256']==SHA(prepared_raw) and q['compiler_sha256']==prepared['toolchain']['gfortran']['sha256']
                build=build_audit(store,root+'build/',obs,'hydraulic-reference.exe',source,prepared,opt)
                raw=store.get(root+'build/tillage.f90');assert inverse_diagnostic(raw,'hybrid_tillage_hydraulic_cache_witness')==physical and raw==controller.diagnostic(physical)
                for command in build['commands']:
                    if command['kind']!='original_initialization':continue
                    model=int(command['command'][-1]);item=independent_equations(store.get(obs+command['stdout']),model);item.update(optimization=opt,actual_source=source)
                    (baseline if kind=='weighted' else joined).append(item)
                    work=root+'density-'+command['command'][-2]+'-model-'+str(model)+'/'
                    for name,digest in prepared['inputs']['HYBRID_GRASSGROWTH_WATER'].items():assert SHA(store.get(work+name))==digest
                spellings.append(controller_digest(store,source,'tests/nomacro_drainage/original_tillage_composition38_'+('weighted_witness' if kind=='weighted' else 'process_probe')+'.py',q['controller_sha256']))
            root='builds/tillage-composition38-native-'+opt+'-v1/build/'
            build=build_audit(store,root,root,'coupled-state.exe',PROCESS_SOURCE,prepared,opt)
            assert len(build['commands'])==87 and store.get(root+'tillage.f90')==state.setup_source(factory.source(original)) and store.get(root+'driver.f90')==state.driver().encode()
            q=json.loads(store.get('observations/tillage-composition38-native-windows-v1/RESULT.json'));assert q['actual_source']==PROCESS_SOURCE and q['original_initialization_calls']==168 and q['native_negative_executions']==144 and q['physical_model_days']==q['dynamic_SWAP_calls']==0
            assert q['original_provider_record_sha256']==SHA(prepared_raw) and q['actual_compiler_sha256']==prepared['toolchain']['gfortran']['sha256']
            spellings.append(controller_digest(store,PROCESS_SOURCE,'tests/nomacro_drainage/original_tillage_composition38_state_probe.py',q['controller_sha256']))
            for item in [v for v in q['contexts'] if v['optimization']==opt]:
                phase,model=item['phase'],item['model'];label=str(phase)+'-'+str(model);raw=store.get(root+label+'.bin');parsed=native(raw,phase,model)
                assert SHA(raw)==item['native_sha256'] and raw==store.get(root+label+'.bin.cold.bin')
                assert item['restore_refusals']==8 and len(item['native_refusals'])==11 and item['all_owned_fields_overwritten_then_restored']
                for mode in ['warm','cold']:
                    for name,digest in prepared['inputs']['HYBRID_GRASSGROWTH_WATER'].items():assert SHA(store.get('builds/tillage-composition38-native-'+opt+'-v1/contexts/'+label+'-'+mode+'/'+name))==digest
                for role,digest in item['native_refusals'].items():
                    poison=store.get(root+label+'-'+role+'.bin');assert SHA(poison)==digest and poison!=raw
                    commands=[c for c in build['commands'] if c['kind']=='native_negative' and c['command'][1:4]==[str(phase),str(model),'cold_reject'] and c['command'][-1].endswith(label+'-'+role+'.bin')]
                    assert len(commands)==1 and b'COUPLED_NATIVE_REFUSAL_NO_HOST_OR_PRIVATE_MUTATION' in store.get(root+commands[0]['stdout'])
                previous=store.get(root+label+'-previous-reference.bin');previous_native(previous,phase,model)
                assert previous==prior.get('builds/tillage-hydraulic37-native-O0-v1/build/'+label+'.bin')
                assert SHA(previous)==item['foreign_previous_reference_sha256'] and item['foreign_previous_reference_actual_source']=='89cac208f116b64ec26135f8cfd70c780eea75d9' and item['foreign_previous_reference_refusals']==1
                commands=[c for c in build['commands'] if c['kind']=='native_negative' and c['command'][-1].endswith(label+'-previous-reference.bin')]
                assert len(commands)==1 and b'COUPLED_NATIVE_REFUSAL_NO_HOST_OR_PRIVATE_MUTATION' in store.get(root+commands[0]['stdout'])
                parsed.update(optimization=opt,actual_source=PROCESS_SOURCE,genuine_previous_native_refused=True);natives.append(parsed)
        failure=json.loads(store.get('observations/TILLAGE_COMPOSITION38_TEXTURE_HARNESS_COMPILE_FAILURE_V1.json'));assert failure['compiler_returncode']==1 and failure['O2_execution']=='NOT_EXECUTED'
        assert b"Symbol 'iun_min2'" in store.get('builds/tillage-composition38-texture-reference-O0-v1/build/command-0.stderr')
        for name in store.names:store.get(name)
    assert len(reader_records)==4 and len(baseline)==len(joined)==len(natives)==12
    return dict(status='INDEPENDENT_WINDOWS_ORIGINAL_TEXTURE_DEPENDENCY_WEIGHTED_POSITIVES_MODEL2_READER_DOMAIN_PROCESS_AND_NATIVE_CUSTODY_PASS',actual_archive_source=RAW_SOURCE,actual_original_source=ORIGINAL_SOURCE,actual_reader_source=READER_SOURCE,actual_process_native_source=PROCESS_SOURCE,physical_source_sha256=PHYSICAL,reader_contexts=reader_records,original_weighted_positive_contexts=baseline,joined_process_contexts=joined,native_contexts=natives,actual_controller_git_and_working_spellings=spellings,fresh_native_cold_contexts=12,native_mutant_refusals=132,restore_refusals=96,genuine_previous_native_refusals=12,model_reader_contexts=6,domain_controls=14,original_positive_negative_and_harness_failure_roles_preserved=True,active_management_admitted=False,compiler_executions=0,model_executions=0)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();q=audit();a.output.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8',newline='\n');print(q['status'])
