"""Independent native layout, source, SDK and actual control audit; no replay."""
from contextlib import ExitStack
from pathlib import Path
import argparse,ast,hashlib,json,math,struct,subprocess,sys
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
R=Path(__file__).resolve().parents[2]
PRODUCER='f22a4d540669d94694f1f251ec0ca606c43d2c1f'
RAW_SOURCE='de3bf653bb98d910b583cd1b8a9bf51c346076a9'
PHYSICAL='6b0a303eecf1581b7a8c5e9aa68e338949966f314a75bf7dcb796acecd1bda91'
SHA=lambda b:hashlib.sha256(b).hexdigest()
git=lambda *v:subprocess.check_output(['git',*v],cwd=R)


def crc64(raw):
    # Independent serial bit-input form; production uses bounded32bit halves.
    value=0
    for byte in raw:
        for bit in range(7,-1,-1):
            carry=((value>>63)^((byte>>bit)&1))&1
            value=(value<<1)&0xffffffffffffffff
            if carry:value^=0x42f0e1eba9ea3693
    return value


def private_native(raw,phase,model,binding):
    assert raw[:8]==(b'SW5TWI01' if phase==1 else b'SW5TWP01')
    assert raw[8:72]==PHYSICAL.encode() and raw[72:136]==binding
    assert struct.unpack_from('<8i',raw,136)==(1,2,phase,2,model,1,2,2)
    assert struct.unpack_from('<d',raw,168)==(2.0,)
    at=176
    for _ in range(4):assert struct.unpack_from('<2i',raw,at)==(1,2);at+=8
    # Explicit declared field order, independently of the generator dictionaries.
    names=['Date_tillage','Z_tillage','I_tillage','TAB_Rho_tillage','TAB_Rho_cons','TAB_K_R_cons']
    if phase==2:names+=['Rho_tillage','Rho_cons','K_R_cons']
    if model==3:
        names+=['TAB_Rho_match','TAB_N_match']
        if phase==2:names+=['Rho_match','N_match','Slope_match']
    for name in names:
        n=3 if name=='Date_tillage' else 2
        assert struct.unpack_from('<'+str(n)+'d',raw,at)==tuple(float(v) for v in range(1,n+1));at+=n*8
    assert at==len(raw)
    return dict(bytes=len(raw),phase=phase,model=model,defined_arrays=names)


def native(raw,phase,model):
    binding=(b'abcdef'[(phase-1)*3+model-1:(phase-1)*3+model])*64
    assert raw[:8]==b'S5TCJ001' and raw[8:72]==PHYSICAL.encode() and raw[72:136]==binding
    assert struct.unpack_from('<5i',raw,136)==(1,phase,5,113,42)
    nl,nn,nc=5,113,42
    at=156;pond=struct.unpack_from('<d',raw,at)[0];at+=8
    inventory=[('layer','i',nn),('bottom','i',nl),('dz','d',nn),('disnod','d',nn),('zbot','d',nn),('density','d',nl),('parameters','d',nc*nl),('hydraulics','d',nc*nn),('water','d',nn),('pressure','d',nn),('residual','d',nn),('saturated','d',nn),('layer_saturated','d',nl),('layer_conductivity','d',nl)]
    fields={}
    for name,kind,size in inventory:
        fields[name]=struct.unpack_from('<'+str(size)+kind,raw,at);at+=size*(4 if kind=='i' else 8)
        assert all(math.isfinite(x) for x in fields[name])
    assert pond==0 and fields['density']==(1300.0,)*nl
    assert all(v>0 for v in fields['dz']) and list(fields['layer'])==sorted(fields['layer'])
    assert set(fields['layer'])==set(range(1,nl+1))
    assert fields['bottom']==tuple(max(i+1 for i,v in enumerate(fields['layer']) if v==layer) for layer in range(1,nl+1))
    p=fields['parameters'];h=fields['hydraulics']
    assert tuple(p[i*nc] for i in range(nl))==(.02,.02,.02,.01,.01)
    # Original TTUTIL decimal conversion differs from Python float(decimal).
    # Preserve its actual bits; whole streams are compared to genuine prior O0.
    assert fields['layer_saturated']==tuple(p[i*nc+1] for i in range(nl))
    assert fields['layer_conductivity']==tuple(p[i*nc+2] for i in range(nl))
    for node,layer in enumerate(fields['layer']):
        assert h[node*nc:node*nc+12]==p[(layer-1)*nc:(layer-1)*nc+12]
        assert h[node*nc+24]==h[node*nc+1]-h[node*nc]
        assert fields['residual'][node]==h[node*nc] and fields['saturated'][node]==h[node*nc+1]
        assert fields['residual'][node]<=fields['water'][node]<=fields['saturated'][node]
    size=struct.unpack_from('<q',raw,at)[0];at+=8
    assert 136<=size<=67108864 and at+size+8==len(raw)
    nested=private_native(raw[at:at+size],phase,model,binding)
    assert crc64(raw[136:-8])==struct.unpack('<Q',raw[-8:])[0]
    return dict(bytes=len(raw),sha256=SHA(raw),phase=phase,model=model,native_magic='S5TCJ001',actual_original_Grassgrowth_dimensions=[nl,nn,nc],actual_original_saturation_parameter_bits=[p[i*nc+1].hex() for i in range(nl)],physical_active_fields=list(fields),nested_private=nested,all_active_hydraulic_cache_and_alias_values_retained=True)


def function_text(raw,name):
    text=raw.decode('utf8');tree=ast.parse(text)
    functions=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==name]
    assert len(functions)==1
    return ast.dump(functions[0],include_attributes=False)


def remove_block(raw,start,end):
    lo=raw.index(start);hi=raw.index(end,lo)+len(end)
    return raw[:lo]+raw[hi:]


def simple_branch(raw):
    lo=raw.index(b'   subroutine Adapt_WC_H (TEST)\r\n')
    lo=raw.index(b'   case (1)\r\n',lo);hi=raw.index(b'   case (2)\r\n',lo)
    return raw[lo:hi]


def windows():
    sys.path.insert(0,str(R/'app/hybrid_water'))
    import original_tillage_coupled_checkpoint as factory
    import original_tillage_coupled36_state_probe as controller
    apps=['original_tillage_checkpoint.py','original_tillage_initial_checkpoint.py','original_tillage_workspace_checkpoint.py','original_tillage_matching_reference.py','original_tillage_water_reference.py','original_tillage_coupled_checkpoint.py']
    for name in apps:
        path='app/hybrid_water/'+name
        assert git('show','HEAD:'+path)==git('show',PRODUCER+':'+path)
        assert (R/path).read_bytes().replace(b'\r\n',b'\n')==git('show',PRODUCER+':'+path)
    for name in ['original_tillage_coupled36_state_probe.py','original_tillage_coupled36_discovery.py']:
        path='tests/nomacro_drainage/'+name
        assert function_text((R/path).read_bytes(),'driver')==function_text(git('show',PRODUCER+':'+path),'driver')
    original=git('show',PRODUCER+':reference/swap-4.3.1/patches/NOMACRO-TILLAGE-MATCHING-READS-01/original-tillage.f90')
    matching=git('show',PRODUCER+':reference/swap-4.3.1/patches/NOMACRO-TILLAGE-MATCHING-READS-01/reference-tillage.f90')
    corrected=git('show',PRODUCER+':reference/swap-4.3.1/patches/NOMACRO-TILLAGE-WATER-01/reference-tillage.f90')
    assert SHA(corrected)==PHYSICAL
    records=[]
    with ExitStack() as stack:
        z=Archive(GitArchiveSource(R,RAW_SOURCE),'TILLAGE_COUPLED36_STATE_WINDOWS_RAW_V1',stack)
        assert z.record['sha256']=='20dd64c9dd3fc0f5b7405a6c20bb0a0d3cc91a2af49742e2945268f4d9a5999d'
        prepared_raw=z.get('original-provider/PREPARED.json')
        assert SHA(prepared_raw)=='a2f529bc5d69c9e15bdda4c7aeb643a48685b50e10c2c1fce9eb639faf8a2da5'
        prepared=json.loads(prepared_raw)
        assert prepared['toolchain']['gfortran']['sha256']=='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371'
        prior=Archive(GitArchiveSource(R,'849ed71815766193839f91cfb3fc3fcda0cf46d2'),'ORIGINAL_TILLAGE_MATCHING35_WINDOWS_RAW_V1',stack)
        for opt in ['O0','O2']:
            observed=json.loads(z.get('observations/tillage-coupled36-state-windows-'+opt+'-v3/RESULT.json'))
            assert observed['actual_source']==PRODUCER and observed['selected_optimizations']==[opt]
            assert observed['physical_model_days']==observed['dynamic_SWAP_calls']==0
            assert observed['compiler_executions']==2 and observed['link_executions']==1
            assert (observed['warm_executions'],observed['cold_executions'],observed['native_negative_executions'],observed['original_initialization_calls'])==(6,6,66,78)
            path='tests/nomacro_drainage/original_tillage_coupled36_state_probe.py'
            assert z.get('source/'+PRODUCER+'/'+path)==git('show',PRODUCER+':'+path)
            assert SHA(git('show',PRODUCER+':'+path))==observed['controller_sha256']
            root='builds/tillage-coupled36-state-'+opt+'-v3/'
            module=z.get(root+'build/tillage.f90')
            assert module==factory.source(original) and SHA(module)==observed['generated_sha256']
            assert z.get(root+'build/driver.f90')==controller.driver().encode('utf8')
            base=remove_block(module,b'   type, public :: hybrid_tillage_coupled_state\r\n',b'   public :: hybrid_tillage_write_coupled, hybrid_tillage_read_coupled\r\n\r\n')
            base=remove_block(base,b'   logical function hybrid_tillage_coupled_valid(s, binding) result(ok)\r\n',b'   end subroutine hybrid_tillage_read_coupled\r\n\r\n')
            assert simple_branch(base)==simple_branch(corrected)
            inverse=base.replace(simple_branch(corrected),simple_branch(matching),1)
            assert inverse.count(PHYSICAL.encode())==4
            inverse=inverse.replace(PHYSICAL.encode(),b'4341b1c364ae7ba03e7362d118b136bcc1669c2f19c8ba2609e435983d251ab0')
            inverse=inverse.replace(b'SW5TWI01',b'SW5TMI01').replace(b'SW5TWP01',b'SW5TMP01')
            assert inverse==prior.get('builds/'+opt+'/'+opt+'-reference/production-tillage.f90')
            build=json.loads(z.get(root+'build/BUILD.json'))
            assert build['actual_source']==PRODUCER and build['generated_sha256']==SHA(module)
            assert SHA(z.get(root+'build/coupled-state.exe'))==build['executable_sha256']
            for name,digest in build['original_linked_objects'].items():assert digest==prepared['provider_files']['build/swap-obj/'+name]
            commands=build['commands'];assert len(commands)==81
            for command in commands:
                assert command['returncode']==0
                assert not z.get(root+'build/'+command['stderr'])
                z.get(root+'build/'+command['stdout'])
                if command['kind']=='compiler':
                    assert all(v in command['command'] for v in ['-'+opt,'-fcheck=all','-ffp-contract=off','-march=x86-64','-mtune=generic'])
            for item in observed['contexts']:
                phase,model=item['phase'],item['model'];label=str(phase)+'-'+str(model)
                raw=z.get(root+'build/'+label+'.bin');parsed=native(raw,phase,model)
                assert SHA(raw)==item['native_sha256'] and raw==z.get(root+'build/'+label+'.bin.cold.bin')
                assert raw==z.get('builds/tillage-coupled36-state-O0-v1/build/'+label+'.bin')
                for mode in ['warm','cold']:
                    role=label+'-'+mode
                    for name,digest in prepared['inputs']['HYBRID_GRASSGROWTH_WATER'].items():
                        assert SHA(z.get(root+'contexts/'+role+'/'+name))==digest
                for role,digest in item['native_refusals'].items():
                    poison=z.get(root+'build/'+label+'-'+role+'.bin');assert SHA(poison)==digest and poison!=raw
                    args=[str(phase),str(model),'cold_reject']
                    actual=[v for v in commands if v['kind']=='native_negative' and v['command'][1:4]==args and v['command'][-1].endswith(label+'-'+role+'.bin')]
                    assert len(actual)==1 and b'COUPLED_NATIVE_REFUSAL_NO_HOST_OR_PRIVATE_MUTATION' in z.get(root+'build/'+actual[0]['stdout'])
                    if role=='nan_pond_valid_crc':
                        assert crc64(poison[136:-8])==struct.unpack('<Q',poison[-8:])[0] and math.isnan(struct.unpack_from('<d',poison,156)[0])
                    if role=='finite_density_byte_crc':assert crc64(poison[136:-8])!=struct.unpack('<Q',poison[-8:])[0]
                assert item['restore_refusals']==8 and len(item['native_refusals'])==11 and item['all_owned_fields_overwritten_then_restored'] is True
                parsed.update(optimization=opt,actual_source=PRODUCER,own_fresh_cold_exact=True,all_current_native_bytes_exact_to_original_genuine_O0=True,native_refusals=11,restore_refusals=8)
                records.append(parsed)
        first=json.loads(z.get('observations/tillage-coupled36-state-windows-v1/RESULT.json'))
        assert first['actual_source']=='cd34d911fa387a199e35c6fd88feb1f0aa0f918d' and len(first['contexts'])==6
        assert all(v['optimization']=='O0' for v in first['contexts'])
        assert z.get('builds/tillage-coupled36-state-O2-v1/build/1-1.bin')==b''
        second=json.loads(z.get('observations/tillage-coupled36-state-windows-O2-v2/RESULT.json'))
        assert second['status']=='CENSORED_TECHNICAL_TIMEOUT_NOT_A_PASS' and second['contexts']==[]
        assert second['actual_source']==git('rev-parse','7401b6ae92').decode().strip()
        bounded=json.loads(z.get('observations/TILLAGE_COUPLED36_CRC_COMPILER_REPRODUCER_V3.json'))
        assert all(v['status']=='CENSORED_3SECONDS_NOT_A_PASS' for v in bounded['contexts'][:2])
        assert all(v['status']=='RETURNED' and v['stdout'].strip()=='6C40DF5F0B497347' for v in bounded['contexts'][2:])
        assert b'jmp' in z.get('observations/TILLAGE_COUPLED36_ORIGINAL_O2_CRC_DISASSEMBLY_V1.txt')
        for name in z.names:z.get(name)
    return dict(status='GENUINE_WINDOWS_COUPLED_NATIVE_LAYOUT_CURRENT_SOURCE_ORIGINAL_PHYSICS_PRIVATE_CODEC_INVERSE_SDK_ALL_FIELD_ROLLBACK_COLD_CRC_AND_CENSOR_ROLES_PASS',actual_archive_source=RAW_SOURCE,actual_native_producer=PRODUCER,contexts=records,actual_fresh_cold_contexts=12,actual_native_refusals=132,actual_restore_refusals=96,original_O2_censors_retained=True,old_native_bytes_rebound=False,compiler_or_model_executions=0,active_SWTILL_admitted=False,scientific_management_or_field_qualification=False,actual_verifier_source_sha256=SHA(Path(__file__).read_bytes()))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    value=windows()
    with a.output.open('x',encoding='utf8') as f:json.dump(value,f,indent=2);f.write('\n')
    print(value['status'])
