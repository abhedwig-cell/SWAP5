"""Independent literal boundary64 witnesses; no production parser/model/compiler."""
from pathlib import Path
import argparse,hashlib,json,math,struct,zipfile
from mean7_table60_archive_science import table
from mean7_constituents61_archive_science import scalar
from mean7_constituents61_native_law_science import law
from coefficient55_checkpoint_science import native_records
H=lambda b:hashlib.sha256(b).hexdigest()
PROBE_BLOCK_SHA256='edb17c5fc416ad1c11c3f471b534b4d29a53d37042d9c92b067cea9d4ca98d43'


def observe(inputs,build,profile,witness):
    br=(build/'BUILD.json').read_bytes();meta=json.loads(br)
    pr=(profile/'RESULT.json').read_bytes();prior=json.loads(pr)
    wr=(witness/'RESULT.json').read_bytes();q=json.loads(wr)
    assert q['status']=='REAL_ORIGINAL_RESTORED_SNOW67_CACHE_HYDRAULIC_MATRIX_WITNESS_PASS_ZERO_MODEL_DAYS'
    assert q['physical_model_days']==0 and q['Fortran_compiler_commands']==2 and q['native_initializations']==3
    assert q['actual_BUILD_sha256']==prior['actual_BUILD_sha256']==H(br)
    assert q['actual_model_producer']==prior['actual_source'] and q['original_profile_sha256']==H(pr)
    files={n:(inputs/n).read_bytes() for n in meta['inputs']}
    assert {n:H(b) for n,b in files.items()}==meta['inputs']==prior['input_inventory']
    original=(witness/'original-swap_main.f90').read_bytes();assert original==(build/'swap_main.f90').read_bytes()
    assert H(original)==meta['identity']['donor_generated']['swap_main.f90']==q['source_inverse']['original_raw_sha256']
    changed=(witness/'readonly-theta-main.f90').read_bytes();assert H(changed)==q['source_inverse']['probe_sha256']
    text=changed.decode('cp1252').replace('\r\n','\n');base=original.decode('cp1252').replace('\r\n','\n')
    begin=text.index('   block\n');end=text.index('   end block\n',begin)+len('   end block\n')
    block=text[begin:end];assert H(block.encode('cp1252'))==PROBE_BLOCK_SHA256;assert 'HYBRID_DAY_RETURN' not in block and 'call mean7_input_witness(witness_unit)' in block
    inverse=text[:begin]+text[end:]
    inverse=inverse.replace('use MOD_grid, only: numnod,dz,layer,disnod','use MOD_grid, only: numnod',1)
    inverse=inverse.replace('use Variables, only: t1900, flrunend, h, gwl, qbot,theta,k,kmean,dimoca,q,volact,swbotb\nuse MOD_swap_base,only:swmacro,swsolu,swdra,swhea,swcalt\nuse MOD_SoilTemperature,only:tsoil,heacon,heacap,tetop,tebot\nuse MOD_snow,only:ssnow,slw,gsnow,snrai\nuse MOD_Kavg_Szym,only:mean7_input_witness','use Variables, only: t1900, flrunend, h, gwl, qbot',1)
    assert inverse==base
    linked=q['actual_linked_objects'];identity=meta['identity']
    assert {name:linked[name]['sha256'] for name in identity['donor_objects']}==identity['donor_objects']
    for name,item in linked.items():
        assert H(Path(item['path']).read_bytes())==item['sha256']
        if name not in identity['donor_objects']:assert Path(item['path'])==build/name
    assert H(Path(q['commands'][0]['command'][-1]).read_bytes())==q['probe_object_sha256']
    assert H(Path(q['commands'][1]['command'][2]).read_bytes())==q['probe_executable_sha256']
    for cmd in q['commands']:
        assert cmd['returncode']==(100 if cmd['role'].startswith('native-day-') else 0)
        for stream in ('stdout','stderr'):assert H((witness/(cmd['role']+'.'+stream)).read_bytes())==cmd[stream+'_sha256']
    parameters=table(files['Kavg_Szymkiewicz_0001_0034.unf']);obs=[]
    kind=int(scalar(files['swap.swp'],'SWSOLU'));bottom=int(scalar(files['swap.swp'],'SWBOTB'));drain=int(scalar(files['swap.swp'],'SWDRA'))
    for item in q['observations']:
        day=item['day'];cp=(profile/'trajectory'/f'accepted-column-1-day-{day}.zip').read_bytes();assert H(cp)==item['original_checkpoint_sha256']
        import io
        with zipfile.ZipFile(io.BytesIO(cp)) as z:
            manifest=json.loads(z.read('checkpoint.json'));native=z.read('macro.bin');endraw=z.read('result.end')
        assert manifest['binding']==meta['binding'];row=manifest['receipt'];assert row['day']==day
        for name,pin in manifest['files'].items():assert H({'macro.bin':native,'result.end':endraw}[name])==pin
        root=witness/f'day-{day}'/'original';hyd=(root/'native-hydraulic-witness.bin').read_bytes();matrix=(root/'native-mean7-input-witness.bin').read_bytes();theta=(root/'native-theta-dz-witness.bin').read_bytes()
        for name,b in [('native-hydraulic-witness.bin',hyd),('native-mean7-input-witness.bin',matrix)]:
            assert H(b)==item['additional_read_only_witnesses'][name]['sha256'] and len(b)==item['additional_read_only_witnesses'][name]['bytes']
        assert H(theta)==item['native_theta_dz_sha256']
        n,*flags=struct.unpack_from('<7i',hyd);assert n==34 and flags==[0,kind,bottom,drain,1,int(scalar(files['swap.swp'],'SWCALT'))]
        at=28;arrays={}
        for name,count in [('h',n),('theta',n),('k',n+1),('kmean',n+1),('dimoca',n),('dz',n),('q',n+1),('disnod',n+1),('tail',4)]:
            arrays[name]=struct.unpack_from('<'+str(count)+'d',hyd,at);at+=8*count
        layers=struct.unpack_from('<34i',hyd,at);assert at+4*n==len(hyd)
        records=native_records(files['Kavg_Szymkiewicz_0001_0034.unf'])
        assert layers==struct.unpack('<34i',records[1]) and arrays['dz']==struct.unpack('<34d',records[2])
        assert matrix==struct.pack('<6i',*parameters['header'])+parameters['native_parameter_bits']
        assert struct.unpack_from('<34d',theta,4)==arrays['theta'] and struct.unpack_from('<34d',theta,4+8*n)==arrays['dz']
        assert list(arrays['h'])==row['pressure_head_cm'] and arrays['h']==struct.unpack('<34d',native_records(endraw)[3])
        assert all(math.isfinite(v) for values in arrays.values() for v in values)
        assert all(v>=0 for name in ('theta','k','kmean','dimoca') for v in arrays[name])
        water=abs(math.fsum(t*dz for t,dz in zip(arrays['theta'],arrays['dz']))-row['stock_end_cm'][0]);assert water<=1e-10
        hydraulic=None
        if bottom==1 and (kind or flags[-1]==2):
            header=[2,n,0,1,1,0,1,0,1,2,1,0,1] if kind==1 else [14,n,0,0,1,0,1,0,1,2,1,0,0]
            needle=struct.pack('<'+str(len(header))+'i',*header)*2;assert native.count(needle)==1
            offset=native.index(needle)+len(needle);carry=native[offset:offset+8*(5*n+4)]
            expected=b''.join(struct.pack('<'+str(len(arrays[name]))+'d',*arrays[name]) for name in ('h','theta','k','kmean','dimoca'))+struct.pack('<2d',*arrays['tail'][:2])
            assert carry==expected
            hydraulic=dict(original_hydraulic_carry_bits_exact=True,bytes=len(carry),native_domain=header)
        from mean7_snow67_temperature_law import native_law
        temperature=(root/'native-theta-dz-temperature-witness.bin').read_bytes()
        pin=item['additional_read_only_witnesses']['native-theta-dz-temperature-witness.bin'];assert H(temperature)==pin['sha256'] and len(temperature)==pin['bytes']
        constitutive=native_law(temperature,native,endraw,files,row)
        cache=(root/'native-snow-cache-witness.bin').read_bytes();pin=item['additional_read_only_witnesses']['native-snow-cache-witness.bin'];assert H(cache)==pin['sha256'] and len(cache)==pin['bytes']==4+8*(2*n+6) and struct.unpack_from('<i',cache)[0]==n
        values=struct.unpack_from('<'+str(2*n+6)+'d',cache,4);assert all(map(math.isfinite,values)) and min(values[:2*n])>0 and min(values[-4:])>=0
        payload=cache[4:4+8*(2*n+2)];assert native.count(payload)==1;cache_at=native.index(payload)
        assert values[-4]==row['stock_end_cm'][2] and values[-4]==struct.unpack('<d',native_records(endraw)[6])[0] and values[-3]==struct.unpack('<d',native_records(endraw)[7])[0]
        obs.append(dict(day=day,original_complete_thermal_cache_bits_exact=True,thermal_cache_offset=cache_at,thermal_cache_bytes=len(payload),restored_snow_cm=values[-4],restored_liquid_snow_cm=values[-3],water_stock_error_cm=water,original_hydraulic_carry=hydraulic,constituent_law=constitutive,all_immutable_matrix_bits_exact=True,actual_active_runtime_SWCALT=flags[-1],original_input_SWCALT=scalar(files['swap.swp'],'SWCALT')))
    assert [v['day'] for v in obs]==[1,2,4]
    return dict(independent_reader_sha256=H(Path(__file__).read_bytes()),status='INDEPENDENT_SNOW67_REAL_NATIVE_CACHE_HYDRAULIC_MATRIX_TEMPERATURE_AND_CONSTITUENT_LAWS_PASS',actual_model_producer=q['actual_model_producer'],actual_observer=q['actual_observer'],actual_BUILD_sha256=H(br),witness_result_sha256=H(wr),observations=obs,physical_model_days_this_read=0,compiler_executions_this_read=0,canonical_admission=False)


def main():
    p=argparse.ArgumentParser()
    for k in ('inputs','build','profile','witness','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();q=observe(a.inputs,a.build,a.profile,a.witness);assert not a.output.exists();a.output.write_text(json.dumps(q,indent=2)+'\n');print(q['status'])

if __name__=='__main__':main()
