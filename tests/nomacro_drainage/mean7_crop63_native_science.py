"""Independent crop/root/temperature observations of retained production checkpoints.

No production loader, compiler or model is executed. Interface mirrors at READY
are distinguished from the restored WOFOST state owner, which original restart
reads before its interface is refreshed on the next crop call.
"""
from pathlib import Path
from decimal import Decimal, localcontext
import argparse, csv, hashlib, io, json, math, struct, sys, traceback, zipfile
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'app/hybrid_water'))
from mean7_thermal62_archive_science import checkpoint, table
from mean7_thermal62_native_law_science import native_law

H = lambda b: hashlib.sha256(b).hexdigest()


def observe(profile, build, inputs, probe):
    prior = json.loads((profile/'RESULT.json').read_bytes())
    br = (build/'BUILD.json').read_bytes(); meta = json.loads(br)
    witness_report = json.loads((probe/'RESULT.json').read_bytes())
    assert witness_report['status'] == 'REAL_ORIGINAL_RESTORED_CROP_ROOT_THERMAL_READ_ONLY_WITNESS_ZERO_MODEL_DAYS_PASS'
    assert witness_report['actual_BUILD_sha256'] == prior['actual_BUILD_sha256'] == H(br)
    assert witness_report['actual_model_producer'] == prior['actual_source']
    assert witness_report['physical_model_days'] == 0
    assert witness_report['Fortran_compiler_commands'] == 2
    assert all(c['returncode'] == (100 if c['role'].startswith('native-day-') else 0) for c in witness_report['commands'])
    for c in witness_report['commands']:
        for stream in ('stdout', 'stderr'):
            assert H((probe/(c['role']+'.'+stream)).read_bytes()) == c[stream+'_sha256']
    for item in witness_report['actual_linked_objects'].values():
        assert H(Path(item['path']).read_bytes()) == item['sha256']
    source = (probe/'readonly-theta-main.f90').read_bytes()
    original = (probe/'original-swap_main.f90').read_bytes()
    assert H(original) == meta['identity']['donor_generated']['swap_main.f90']
    assert H(source) == witness_report['source_inverse']['probe_sha256']
    text = source.decode('cp1252').replace('\r\n', '\n')
    start = text.index('   block\n      integer::witness_unit\n')
    end = text.index('   end block\n', start)+len('   end block\n')
    text = text[:start]+text[end:]
    text = text.replace('use MOD_grid, only: numnod,dz', 'use MOD_grid, only: numnod', 1)
    imports = 'use Variables, only: t1900, flrunend, h, gwl, qbot,theta\nuse MOD_SoilTemperature,only:tsoil\nuse plant_interface,only:rd,lai,dvs,wrt,noddrz,croptype,icrop\nuse MOD_cropdevelopment,only:wroot_node,wroot_node_top,cumdens_top,lrv_node\nuse MOD_wofost,only:s_act'
    assert text.count(imports) == 1
    text = text.replace(imports, 'use Variables, only: t1900, flrunend, h, gwl, qbot', 1)
    assert text == original.decode('cp1252').replace('\r\n', '\n')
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
        cp = checkpoint(archive, meta, parameters, actual_inputs, day)
        raw = (probe/f'day-{day}/original/native-crop-root-temperature-witness.bin').read_bytes()
        assert H(raw) == item['native_theta_dz_sha256']
        n = struct.unpack_from('<i', raw)[0]
        assert n == 34 and len(raw) == 4+24*n+44+8*(4*n+1)+16
        thermal = raw[:4+24*n]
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
    # Wet WOFOST selects oxygen feedback; the dry corners select drought.
    # Observe the actual input, not a crop-mode inference about moisture.
    from mean7_thermal62_archive_science import scalar
    dry_initial = scalar(actual_inputs['swap.swp'],'GWLI') < -1000
    if dry_initial: assert any(v['drought_reduction_cm'] > 0 for v in stress)
    elif kind == 2: assert any(v['oxygen_reduction_cm'] > 0 for v in stress)
    cold = prior['own_cold'][0]
    assert cold['start'] == 2 and cold['end'] == 4 and cold['exact_complete_native'] and cold['origin_unchanged']
    warm = (profile/'trajectory/accepted-column-1-day-4.zip').read_bytes()
    endpoint = (profile/'own-cold-2/accepted-column-1-day-4.zip').read_bytes()
    with zipfile.ZipFile(io.BytesIO(warm)) as a, zipfile.ZipFile(io.BytesIO(endpoint)) as b:
        for name in ('macro.bin','result.end'): assert a.read(name) == b.read(name)
    return dict(status='INDEPENDENT_ACTIVE_CROP_ROOT_NATIVE_DIMENSIONAL_THERMAL_UPTAKE_EVENT_AND_COLD_PASS',
                actual_model_producer=prior['actual_source'], actual_BUILD_sha256=H(br), crop_type=kind,
                observations=observations, actual_output_uptake_and_stress=stress,
                selected_stress='drought' if dry_initial else 'oxygen' if kind==2 else 'measured_no_reduction_in_wet_simple_fixture',
                complete_native_cold_event_endpoint_exact=True, compiler_executions=0, model_executions=0,
                whole_oxygen_physics='NOT_QUALIFIED', heat_energy_PDE_equivalence='NOT_QUALIFIED',
                historical_field_calibration=False, canonical_admission=False)


def main():
    parser = argparse.ArgumentParser()
    for name in ('profile','build','inputs','probe','output'): parser.add_argument('--'+name,type=Path,required=True)
    args = parser.parse_args(); assert not args.output.exists()
    try:
        with localcontext() as ctx:
            ctx.prec = 80
            result = observe(args.profile,args.build,args.inputs,args.probe)
    except Exception as error:
        result = dict(status='FAILED_INDEPENDENT_CROP63_NATIVE_SCIENCE_NOT_QUALIFIED',error=repr(error),traceback=traceback.format_exc())
        raise
    finally: args.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print(result['status'])


if __name__ == '__main__': main()
