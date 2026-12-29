"""Independent literal boundary64 witnesses; no production parser/model/compiler."""
from pathlib import Path
import argparse,csv,hashlib,io,json,math,struct,subprocess,traceback,zipfile
from mean7_table60_archive_science import table
from mean7_constituents61_archive_science import scalar
from mean7_constituents61_native_law_science import law
from coefficient55_checkpoint_science import native_records
H=lambda b:hashlib.sha256(b).hexdigest()
PROBE_BLOCK_SHA256='d4830c4e242732052b3013718c215611cba74e590ebb1a68e1c46a61d11e40a9'
CROP_PROBE_BLOCK_SHA256='ba6fc3f18b7de55f706b8fea9c8aa4419dafcf9deb6f19dff5ea141ad31fdda9'


def hydraulic(inputs,build,profile,witness):
    br=(build/'BUILD.json').read_bytes();meta=json.loads(br)
    pr=(profile/'RESULT.json').read_bytes();prior=json.loads(pr)
    wr=(witness/'RESULT.json').read_bytes();q=json.loads(wr)
    assert q['status']=='REAL_ORIGINAL_RESTORED_CROP_BOUNDARY66_HYDRAULIC_MATRIX_WITNESS_PASS_ZERO_MODEL_DAYS'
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
    crop_begin=text.index('   block\n',end);assert crop_begin==end
    crop_end=text.index('   end block\n',crop_begin)+len('   end block\n')
    assert H(text[crop_begin:crop_end].encode('cp1252'))==CROP_PROBE_BLOCK_SHA256
    inverse=text[:begin]+text[crop_end:]
    inverse=inverse.replace('use MOD_grid, only: numnod,dz,layer,disnod','use MOD_grid, only: numnod',1)
    inverse=inverse.replace('use Variables, only: t1900, flrunend, h, gwl, qbot,theta,k,kmean,dimoca,q,volact,swbotb\nuse MOD_swap_base,only:swmacro,swsolu,swdra,swhea,swcalt\nuse MOD_SoilTemperature,only:tsoil\nuse MOD_Kavg_Szym,only:mean7_input_witness\nuse plant_interface,only:rd,lai,dvs,wrt,noddrz,croptype,icrop\nuse MOD_cropdevelopment,only:wroot_node,wroot_node_top,cumdens_top,lrv_node\nuse MOD_wofost,only:s_act','use Variables, only: t1900, flrunend, h, gwl, qbot',1)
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
            header=[1,n,0,1,1,0,0,0,1] if kind==1 else ([3,n,0,2,1,0,0,0,1,flags[-1],1,0,1] if kind==2 else [5,n,0,0,1,0,0,0,1,2,1,0,0])
            needle=struct.pack('<'+str(len(header))+'i',*header)*2;assert native.count(needle)==1
            offset=native.index(needle)+len(needle);carry=native[offset:offset+8*(5*n+4)]
            expected=b''.join(struct.pack('<'+str(len(arrays[name]))+'d',*arrays[name]) for name in ('h','theta','k','kmean','dimoca'))+struct.pack('<2d',*arrays['tail'][:2])
            assert carry==expected
            hydraulic=dict(original_hydraulic_carry_bits_exact=True,bytes=len(carry),native_domain=header)
        from mean7_thermal_boundary65_temperature_law import native_law
        temperature=(root/'native-theta-dz-temperature-witness.bin').read_bytes()
        pin=item['additional_read_only_witnesses']['native-theta-dz-temperature-witness.bin'];assert H(temperature)==pin['sha256'] and len(temperature)==pin['bytes']
        constitutive=native_law(temperature,native,endraw,files,row)
        obs.append(dict(day=day,water_stock_error_cm=water,original_hydraulic_carry=hydraulic,constituent_law=constitutive,all_immutable_matrix_bits_exact=True,actual_active_runtime_SWCALT=flags[-1],original_input_SWCALT=scalar(files['swap.swp'],'SWCALT')))
    assert [v['day'] for v in obs]==[1,2,4]
    return dict(independent_reader_sha256=H(Path(__file__).read_bytes()),status='INDEPENDENT_CROP_BOUNDARY66_REAL_NATIVE_HYDRAULIC_CARRY_MATRIX_AND_CONSTITUENT_LAWS_PASS',actual_model_producer=q['actual_model_producer'],actual_observer=q['actual_observer'],actual_BUILD_sha256=H(br),witness_result_sha256=H(wr),observations=obs,physical_model_days_this_read=0,compiler_executions_this_read=0,canonical_admission=False)



def crop_root(profile,build,inputs,probe,require_stress='observe'):
    from mean7_thermal_boundary65_temperature_law import native_law
    prior=json.loads((profile/'RESULT.json').read_bytes());br=(build/'BUILD.json').read_bytes();meta=json.loads(br);witness_report=json.loads((probe/'RESULT.json').read_bytes())
    actual_inputs = {name:(inputs/name).read_bytes() for name in prior['input_inventory']}
    assert {name:H(raw) for name,raw in actual_inputs.items()} == prior['input_inventory'] == meta['inputs']
    policy = json.loads(actual_inputs['mean7-crop-reference.json']); kind = policy['crop_type']
    assert kind in (1, 2)
    parameters = table(actual_inputs['Kavg_Szymkiewicz_0001_0034.unf'])
    rows = [json.loads(v) for v in (profile/'trajectory/daily.jsonl').read_bytes().splitlines()]
    assert len(rows) == 4
    observations = []
    for item in witness_report['observations']:
        day = item['day']; archive = (profile/'trajectory'/f'accepted-column-1-day-{day}.zip').read_bytes()
        assert H(archive) == item['original_checkpoint_sha256']
        with zipfile.ZipFile(io.BytesIO(archive)) as z:cp=dict(native=z.read('macro.bin'),end=z.read('result.end'))
        raw = (probe/f'day-{day}/original/native-crop-root-temperature-witness.bin').read_bytes()
        pin=item['additional_read_only_witnesses']['native-crop-root-temperature-witness.bin'];assert H(raw)==pin['sha256'] and len(raw)==pin['bytes']
        n = struct.unpack_from('<i', raw)[0]
        assert n == 34 and len(raw) == 4+24*n+44+8*(4*n+1)+16
        thermal = raw[:4+24*n]
        assert thermal==(probe/f'day-{day}/original/native-theta-dz-temperature-witness.bin').read_bytes()
        law = native_law(thermal, cp['native'], cp['end'], actual_inputs, rows[day-1])
        nodes, crop_type, occurrence, rd, lai_mirror, dvs, wrt_mirror = struct.unpack_from('<3i4d', raw, len(thermal))
        assert crop_type == kind and 0 <= nodes <= n
        at = len(thermal)+44
        mass = struct.unpack_from('<34d', raw, at)
        density = struct.unpack_from('<34d', raw, at+8*n)
        cumulative = struct.unpack_from('<35d', raw, at+16*n)
        length = struct.unpack_from('<34d', raw, at+8*(3*n+1))
        wrt, lai = struct.unpack_from('<2d', raw, len(raw)-16)
        widths = struct.unpack_from('<34d', thermal, 4+8*n)
        assert all(math.isfinite(v) for v in (rd,dvs,lai_mirror,wrt_mirror,wrt,lai,*mass,*density,*cumulative,*length))
        entry = dict(day=day, nodes_in_rootzone=nodes, crop_type=kind, occurrence=occurrence,
                     RD_cm=rd, DVS=dvs, restored_WOFOST_WRT_kg_ha=wrt, restored_WOFOST_LAI=lai,
                     READY_interface_WRT_kg_ha=wrt_mirror, READY_interface_LAI=lai_mirror,
                     original_checkpoint_sha256=H(archive), witness_sha256=H(raw), thermal=law)
        if day == 2:
            assert nodes >= 2 and rd > 0 and dvs > 0 and occurrence == 1
            if kind == 2:
                assert wrt > 0 and lai > 0
                expected_mass = [(cumulative[i+1]-cumulative[i])*wrt for i in range(nodes)]
                expected_density = [0.0]*nodes
                for i in range(1,nodes): expected_density[i] = .5*(mass[i-1]/widths[i-1]+mass[i]/widths[i])
                expected_density[0] = max(0.,2*mass[0]/widths[0]-expected_density[1])
                expected_density = [v*.01 for v in expected_density]
                mass_error = max(abs(a-b) for a,b in zip(mass,expected_mass))
                density_error = max(abs(a-b) for a,b in zip(density,expected_density))
                limit = 128*2**-52*max(1.,wrt,*mass,*density)
                assert mass_error <= limit and density_error <= limit
                assert abs(math.fsum(mass[:nodes])-wrt) <= limit
                assert max(density[:nodes]) > 0
                entry.update(root_mass_distribution_error_kg_ha=mass_error, root_concentration_error_kg_m3=density_error,
                             dimension_law='(kg/ha/cm)*0.01 = kg/m3; no second node-width divisor',
                             dimensional_point_law_pass=True)
            else:
                assert wrt == 0 and all(v == 0 for v in mass)
                entry['simple_growth_witness'] = 'Positive original DVS and RD; WOFOST biomass is correctly inactive'
        elif day == 1:
            assert rd == 0 and nodes == 0 and dvs == 0 and occurrence == 1
        else:
            assert rd == 0 and nodes == 0 and occurrence == 2
            entry['upcoming_harvest_event_crossed'] = True
        observations.append(entry)
    assert [v['day'] for v in observations] == [1,2,4]
    assert any(observations[0]['thermal'][key] != observations[1]['thermal'][key]
               for key in ('temperature_min_C','temperature_max_C'))
    output = (profile/'trajectory/original/result_output.csv').read_bytes()
    lines = [v for v in output.decode('cp1252').splitlines() if v and not v.startswith('*')]
    data = list(csv.DictReader(lines)); assert len(data) == 5
    stress = []
    for i, row in enumerate(data[1:]):
        actual = float(row['TACT']); potential = float(row['TPOT'])
        dry,wet = float(row['TREDDRY']),float(row['TREDWET'])
        assert abs(actual-rows[i]['external_flux_cm'][9]) <= 1e-10
        assert actual >= 0 and potential >= 0 and dry >= 0 and wet >= 0
        assert abs(potential-actual-dry-wet) <= 1e-10
        stress.append(dict(day=i+1,actual_root_uptake_cm=actual,potential_root_uptake_cm=potential,drought_reduction_cm=dry,oxygen_reduction_cm=wet))
    assert all(v['actual_root_uptake_cm'] > 0 for v in stress[1:])
    # Keep actual reduction observations and a separate prospective activation gate.
    # Initial GWLI cannot establish current stress under a different boundary driver.
    from mean7_constituents61_archive_science import scalar
    observed_drought=any(v['drought_reduction_cm']>0 for v in stress)
    observed_oxygen=any(v['oxygen_reduction_cm']>0 for v in stress)
    assert require_stress in ('observe','drought','oxygen')
    if require_stress=='drought':assert observed_drought,'Prospectively required drought branch inactive'
    if require_stress=='oxygen':assert observed_oxygen,'Prospectively required oxygen branch inactive'
    measured_stress='drought_and_oxygen' if observed_drought and observed_oxygen else 'drought' if observed_drought else 'oxygen' if observed_oxygen else 'inactive_counterexample'
    cold = prior['own_cold'][0]
    assert cold['start'] == 2 and cold['end'] == 4 and cold['exact_complete_native'] and cold['origin_unchanged']
    warm = (profile/'trajectory/accepted-column-1-day-4.zip').read_bytes()
    endpoint = (profile/'own-cold-2/accepted-column-1-day-4.zip').read_bytes()
    with zipfile.ZipFile(io.BytesIO(warm)) as a, zipfile.ZipFile(io.BytesIO(endpoint)) as b:
        for name in ('macro.bin','result.end'): assert a.read(name) == b.read(name)
    return dict(status='INDEPENDENT_ACTIVE_CROP_ROOT_NATIVE_DIMENSIONAL_THERMAL_UPTAKE_EVENT_AND_COLD_PASS',
                actual_model_producer=prior['actual_source'], actual_BUILD_sha256=H(br), crop_type=kind,
                observations=observations, actual_output_uptake_and_stress=stress,
                selected_stress=measured_stress, prospectively_required_stress=require_stress,
                initial_GWLI_not_used_as_current_stress_proxy=True,
                stress_inactive_case_qualifies_positive_stress_branch=False,
                complete_native_cold_event_endpoint_exact=True, compiler_executions=0, model_executions=0,
                whole_oxygen_physics='NOT_QUALIFIED', heat_energy_PDE_equivalence='NOT_QUALIFIED',
                historical_field_calibration=False, canonical_admission=False)

def observe(inputs,build,profile,witness,require_stress='observe'):
    hyd=hydraulic(inputs,build,profile,witness);crop=crop_root(profile,build,inputs,witness,require_stress)
    assert hyd['actual_model_producer']==crop['actual_model_producer'] and hyd['actual_BUILD_sha256']==crop['actual_BUILD_sha256']
    return dict(status='INDEPENDENT_COUPLED66_NATIVE_POINT_LAWS_COLD_PASS_WITH_STRESS_INACTIVE_COUNTEREXAMPLE' if crop['selected_stress']=='inactive_counterexample' else 'INDEPENDENT_COUPLED66_NATIVE_POINT_LAWS_COLD_PASS_WITH_MEASURED_ACTIVE_STRESS' if require_stress=='observe' else 'INDEPENDENT_COUPLED66_NATIVE_POINT_LAWS_COLD_AND_PROSPECTIVELY_REQUIRED_STRESS_PASS',actual_model_producer=hyd['actual_model_producer'],actual_BUILD_sha256=hyd['actual_BUILD_sha256'],actual_native_observer_source=hyd['actual_observer'],actual_independent_observer_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=Path(__file__).resolve().parents[2],text=True).strip(),actual_independent_reader_sha256=H(Path(__file__).read_bytes()),hydraulic_matrix_thermal_constituent=hyd,crop_root_thermal_uptake_event_cold=crop,compiler_executions=0,model_executions=0,historical_field_calibration=False,whole_WOFOST_oxygen_or_heat_PDE_qualified=False,canonical_admission=False)

def main():
    p=argparse.ArgumentParser()
    for key in ('inputs','build','profile','witness','output'):p.add_argument('--'+key,type=Path,required=True)
    p.add_argument('--require-stress',choices=('observe','drought','oxygen'),default='observe')
    a=p.parse_args();assert not a.output.exists()
    try:q=observe(a.inputs,a.build,a.profile,a.witness,a.require_stress)
    except Exception as error:q=dict(status='FAILED_INDEPENDENT_COUPLED66_NATIVE_SCIENCE_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc());raise
    finally:a.output.write_bytes(json.dumps(q,indent=2).encode()+b'\n')
    print(q['status'],flush=True)
if __name__=='__main__':main()
