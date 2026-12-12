"""Independent thermal62 retained native and stock/flux observations, without production loaders.

No compiler, model, production descriptor or native validator is imported.
Constitutive CML/theta consistency is a separate real-object witness, not
inferred from a passing integrated conserved-stock ledger.
"""
from datetime import date
from decimal import Decimal, localcontext
from pathlib import Path
import hashlib, io, json, math, re, struct, zipfile
from coefficient55_checkpoint_science import native_records
from coefficient55_archive_science import materialize, rows
from initial_profile_age_ledger import read as age_ledger
from mean7_table60_archive_science import table
from original_output_files import compare

H = lambda raw: hashlib.sha256(raw).hexdigest()
F = struct.Struct('<8s12i64s64s64s64sddi')
STATUS = 'NEW_THERMAL_MEAN7_FOURDAY_DAILY_PREFIX_CONSTITUENT_FULL_NATIVE_COLD_AND_OUTPUT_PASS_ADDITIONAL_INTERFACE_SCIENCE_PENDING'


def scalar(raw, key):
    values = re.findall(r'(?mi)^\s*' + re.escape(key) + r'\s*=\s*([^!\r\n]+)', raw.decode('cp1252'))
    assert len(values) == 1, key
    return float(values[0].strip().replace('D', 'e').replace('d', 'e'))


def geometry(raw):
    records = native_records(raw)
    _, layers, nodes, count, log = struct.unpack('<5i', records[0])
    widths = struct.unpack('<' + str(nodes) + 'd', records[2])
    assert all(math.isfinite(v) and v > 0 for v in widths)
    return widths


def checkpoint(raw, meta, parameters, inputs, day, public_source_sha=None):
    n = meta['project']['nodes']
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert sorted(z.namelist()) == ['checkpoint.json', 'macro.bin', 'result.end']
        m = json.loads(z.read('checkpoint.json'))
        expected = meta['binding']
        if public_source_sha is not None:
            expected = {**expected, 'external_daily': dict(version=1, source_sha256=public_source_sha,
                        coupling_id='mean7-thermal62', forcing='original-project')}
        assert m['binding'] == expected and m['receipt']['day'] == day
        assert set(m['files']) == {'result.end', 'macro.bin'}
        for name, pin in m['files'].items(): assert H(z.read(name)) == pin
        native, end = z.read('macro.bin'), z.read('result.end')
    row = m['receipt']; swp = inputs['swap.swp']
    kind = int(scalar(swp, 'SWSOLU')); assert kind in (0, 1, 2)
    assert native[:8] == {0:b'S5WMT060',1:b'S5MCT061',2:b'S5MAT061'}[kind]
    assert struct.unpack_from('<i', native, 8)[0] == n
    f = F.unpack(native[-F.size:])
    assert f[0] == (b'S5KAV061' if kind else b'S5KAV060') and list(f[1:7]) == list(f[7:13]) == parameters['header']
    assert f[13] == f[14] == parameters['sha256'].encode()
    identity = meta['identity']; assert identity['soil_table_policy'] is None
    binding = H(json.dumps(dict(inputs=sorted(meta['inputs'].items()), soil='original-tspack-v1',
                time=identity['time_step_policy'], water=identity['water_polish_policy'], nodes=n,
                policy=('original-explicit-mean7-constituent-input61-v1' if kind else 'original-explicit-mean7-little-endian-record32-input60-v1')), sort_keys=True, separators=(',', ':')).encode())
    assert f[15] == f[16] == binding.encode()
    assert f[19] == F.size and math.isfinite(f[17]) and f[17] == f[18]
    assert f[17] == (date.fromisoformat(meta['project']['start_date']) - date(1900, 1, 1)).days + 1 + day
    assert struct.unpack_from('<d', native, 12)[0] == f[17]
    records = native_records(end); integer = lambda i: struct.unpack('<i', records[i])[0]
    assert [integer(i) for i in range(3)] == [1, 0, n]
    heads = struct.unpack('<' + str(n) + 'd', records[3]); assert list(heads) == row['pressure_head_cm']
    at = 5; assert integer(at) == scalar(swp, 'SWSNOW') == 0; at += 1
    evaporation = integer(at); assert evaporation == scalar(swp, 'SWREDU') and evaporation in (0, 1, 2)
    at += 1 + (1 if evaporation == 1 else 2 if evaporation == 2 else 0)
    assert integer(at) == scalar(swp, 'SWHYST') == 0; at += 1
    assert integer(at) == scalar(swp, 'SWHEA') == 1; at += 1
    temperature=struct.unpack('<'+str(n)+'d',records[at]);assert all(map(math.isfinite,temperature));at+=1
    if kind==0:
        assert integer(at)==0
        return dict(native=native,end=end,manifest=m,observation=dict(day=day,archive_sha256=H(raw),native_sha256=H(native),end_sha256=H(end),nodes=n,temperature_min_C=min(temperature),temperature_max_C=max(temperature)))
    assert integer(at) == kind and len(records[at+1]) == 8*n and integer(at+2) == 1
    dissolved = struct.unpack('<' + str(n) + 'd', records[at+1])
    assert all(math.isfinite(v) and v >= 0 for v in dissolved)
    widths = geometry(inputs['Kavg_Szymkiewicz_0001_0034.unf'])
    observed = dict(day=day, archive_sha256=H(raw), native_sha256=H(native), end_sha256=H(end),
                    native_dissolved_state_sha256=H(records[at+1]), nodes=n)
    if kind == 1:
        conserved = struct.unpack_from('<' + str(n+2) + 'd', native, 48)
        assert all(math.isfinite(v) and v >= 0 for v in conserved)
        stock = math.fsum(v*dz for v, dz in zip(conserved[:n], widths)) + conserved[n]
        error = abs(stock-conserved[n+1]); assert error <= 1e-10
        assert conserved[n+1] == row['solute_end_mg_cm2']
        observed.update(native_conserved_stock_error_mg_cm2=error,
                        independently_recomputed_CML_theta_constitutive_law=False)
    else:
        fields = n+24; size = 40+16*fields; cache_at = len(native)-F.size-size
        tag, *header = struct.unpack_from('<8s8i', native, cache_at)
        assert tag == b'S5ARC061' and header == [1,n,8,16]*2
        left = native[cache_at+40:cache_at+40+8*fields]
        assert left == native[cache_at+40+8*fields:cache_at+size]
        carry = struct.unpack('<' + str(fields) + 'd', left)
        # Exact layout of the bound original hybrid_age_checkpoint writer.
        # Original read_drainage reads NRLEVS only for DRAMET=3.
        # The genuine MOD_drain default is one for DRAMET=1/2; an unused
        # Part3 input spelling must never determine the serialized shape.
        method = int(scalar(inputs['swap.dra'], 'DRAMET')); assert method in (1,2,3)
        levels = int(scalar(inputs['swap.dra'], 'NRLEVS')) if method == 3 else 1
        assert 1 <= levels <= 5
        offset = cache_at - (8*(3*n+41+levels)+20)
        physical = struct.unpack_from('<' + str(3*n+41+levels) + 'd', native, offset)
        assert all(map(math.isfinite, physical))
        amount = physical[:n]; ageml = physical[n:2*n]; cml = physical[2*n:3*n]
        assert all(v >= 0 for v in (*amount, *ageml, *cml)) and tuple(dissolved) == tuple(ageml)
        pond = physical[3*n]; cumulative = physical[3*n+6:3*n+14]
        exports = physical[3*n+22+levels:3*n+38+levels]
        saved = physical[-3:]; assert len(exports) == 16
        soil = math.fsum(v*dz for v,dz in zip(amount,widths))
        bound = 8192*2**-52*max(1.,*map(abs,saved),abs(soil),abs(pond))
        assert max(abs(soil-saved[0]),abs(pond-saved[1]),abs(soil+pond-saved[2])) <= bound
        assert list(saved)+list(cumulative) == row['age_state_cm_day']
        assert list(exports) == row['age_effluent'][:16]
        bounds = [256*2**-52*max(1.,abs(v*dz)) for v,dz in zip(amount,widths)]
        bounds += [256*2**-52*max(1.,abs(v)) for v in (*cumulative,*exports)]
        assert len(bounds) == fields and all(math.isfinite(v) and abs(v) <= limit for v,limit in zip(carry,bounds))
        observed.update(native_age_stock_error_cm_day=max(abs(soil-saved[0]),abs(soil+pond-saved[2])),
                        exact_AGE_native_cumulative_and_export_receipts=True,
                        numerical_cache_bytes=size, numerical_cache_nonzero=sum(v!=0 for v in carry),
                        numerical_cache_sha256=H(left), native_owner_scaled_cache_bounds_pass=True)
    return dict(native=native, end=end, manifest=m, observation=observed)


def positive(a, profile, build, initial, input_prefix, target, *, suffix):
    raw = a.get(profile+'/RESULT.json'); q = json.loads(raw)
    assert q['status'] == STATUS and q['days'] == 4
    br = a.get(build+'/BUILD.json'); meta = json.loads(br)
    assert H(br) == q['actual_BUILD_sha256'] and meta['inputs'] == q['input_inventory']
    kind=int(q['actual_switches']['SWSOLU']);assert kind in (0,1,2) and q['actual_switches']['SWHEA']==1
    for role in ('donor','kernel'):
        assert H(a.get(build+'/day_'+role+suffix)) == meta['executable_sha256'][role]
    for name,pin in meta['identity']['donor_generated'].items(): assert H(a.get(build+'/'+name)) == pin
    inputs = {name:initial.get(input_prefix+'/'+name) for name in meta['inputs']}
    assert {name:H(value) for name,value in inputs.items()} == meta['inputs']
    parameters = table(inputs['Kavg_Szymkiewicz_0001_0034.unf'])
    target.mkdir(); full = target/'profile'; materialize(a,profile,full)
    (full/'trajectory/original/donor.stdout').write_bytes(a.get(profile+'/trajectory/original/donor.stdout'))
    daily = rows((full/'trajectory/daily.jsonl').read_bytes()); assert len(daily) == 4
    maximum = prefix_max = total = Decimal(0)
    mass_max = mass_prefix = Decimal(0); mass_flow = [Decimal(0)]*6
    with localcontext() as context:
        context.prec = 100
        for day,r in enumerate(daily,1):
            assert r['day'] == day and r['committed'] is True
            residual = sum(r['stock_start_cm'])-sum(r['stock_end_cm'])+sum(r['external_flux_cm'][:7])-sum(r['external_flux_cm'][7:])
            total += residual; maximum = max(maximum,abs(residual)); prefix_max = max(prefix_max,abs(total))
            assert max(abs(residual),abs(total),abs(r['kernel_residual_cm'])) <= Decimal('1e-10')
            if kind == 1:
                ledger = r['solute_ledger_mg_cm2']; first,last = r['solute_start_mg_cm2'],r['solute_end_mg_cm2']
                error = last-first-sum(ledger[2:5])+sum(ledger[5:8]); mass_max=max(mass_max,abs(error))
                mass_flow = [x+y for x,y in zip(mass_flow,ledger[2:8])]
                prefix = last-daily[0]['solute_start_mg_cm2']-sum(mass_flow[:3])+sum(mass_flow[3:])
                mass_prefix=max(mass_prefix,abs(prefix)); assert max(abs(error),abs(prefix),abs(last-ledger[0])) <= Decimal('1e-10')
                assert (ledger[6]>0 if q['actual_switches']['SWDC']==1 else ledger[6]==0)
    checkpoints = {day:checkpoint((full/'trajectory'/f'accepted-column-1-day-{day}.zip').read_bytes(),meta,parameters,inputs,day) for day in (1,2,4)}
    cold = full/'own-cold-2'; resumed = rows((cold/'daily.jsonl').read_bytes())
    canonical = lambda r:{k:v for k,v in r.items() if k != 'revision'}
    assert list(map(canonical,resumed)) == list(map(canonical,daily[2:4]))
    end = checkpoint((cold/'accepted-column-1-day-4.zip').read_bytes(),meta,parameters,inputs,4)
    assert end['native'] == checkpoints[4]['native'] and end['end'] == checkpoints[4]['end']
    output = compare(full/'trajectory/original',cold/'original',meta['identity']['original_output'],2,4,meta['project']['start_date']); assert output
    age = None
    if kind == 2:
        initial_age = next(tuple(map(float,line.split()[1:])) for line in (full/'trajectory/original/donor.stdout').read_text().splitlines() if line.startswith('HYBRID_AGE_CUMULATIVE '))
        age = age_ledger([json.loads(line) for line in (full/'trajectory/daily.jsonl').read_bytes().splitlines()],initial_age)
    elif kind == 1:
        assert daily[0]['solute_start_mg_cm2'] > 0 and any(r['solute_ledger_mg_cm2'][5]>0 for r in daily)
    return dict(status='INDEPENDENT_MEAN7_THERMAL62_NATIVE_STOCK_LEDGER_AND_COMPLETE_COLD_OUTPUT_PASS',
                actual_model_producer=q['actual_source'], actual_BUILD_sha256=H(br), profile_result_sha256=H(raw),
                daily_water_max_cm=str(maximum), every_prefix_water_max_cm=str(prefix_max),
                daily_CDE_max_mg_cm2=str(mass_max), every_prefix_CDE_max_mg_cm2=str(mass_prefix),
                AGE=age, checkpoints=[v['observation'] for v in checkpoints.values()]+[end['observation']],
                exact_complete_native_cold=True, original_output=output,
                compiler_executions=0, model_executions=0, canonical_admission=False)


def public(a,prefix,profile,build,inputs,coupling_source):
    raw=a.get(prefix+'/RESULT.json');q=json.loads(raw);br=a.get(build+'/BUILD.json');meta=json.loads(br)
    assert q['status']=='PUBLIC_MEAN7_DISCARD_EXACT_REPLAY_ACCEPT_DISK_RECOVERY_AND_COMPLETE_NATIVE_IDENTITY_PASS'
    assert q['actual_BUILD_sha256']==H(br) and q['actual_original_profile_result_sha256']==H(a.get(profile+'/RESULT.json'))
    assert q['physical_Fortran_compiler_executions']==0 and (q['public_endpoints'],q['one_day_physical_trials'],q['accepted_public_days'])==(8,4,2)
    assert q['discard_no_state_advance'] and q['replay_exact'] and q['disk_recovery_following_day_exact'] and q['complete_native_endpoint_exact']
    assert q['actual_public_window']==[2,4]
    for cmd in q['support_C_compiler_commands']:assert Path(cmd['command'][0]).stem.lower() in ('cc','gcc','clang') and cmd['returncode']==0
    origin=a.get(profile+'/trajectory/accepted-column-1-day-2.zip');assert H(origin)==q['actual_origin_sha256']
    accepted=a.get(prefix+'/recovered/'+q['actual_public_checkpoint'].replace('\\','/').rsplit('/',1)[1])
    with zipfile.ZipFile(io.BytesIO(accepted)) as z:sha=json.loads(z.read('checkpoint.json'))['binding']['external_daily']['source_sha256']
    assert sha in {H(coupling_source),H(coupling_source.replace(b'\r\n',b'\n')),H(coupling_source.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n'))}
    parameters=table(inputs['Kavg_Szymkiewicz_0001_0034.unf']);endpoint=checkpoint(accepted,meta,parameters,inputs,4,sha);reference=checkpoint(a.get(profile+'/trajectory/accepted-column-1-day-4.zip'),meta,parameters,inputs,4)
    assert endpoint['native']==reference['native'] and endpoint['end']==reference['end']
    return dict(result_sha256=H(raw),public_endpoints=8,one_day_trials_separate=4,accepted_public_days=2,exact_native_public_endpoint=True,compiler_executions_this_read=0,model_executions_this_read=0)
