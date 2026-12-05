"""Independent retained thermal65 science; explicit original paths, no HEAD projection."""
from pathlib import Path
from decimal import Decimal,localcontext
import hashlib,io,json,math,struct,zipfile
from coefficient55_archive_science import materialize,rows
from coefficient55_checkpoint_science import native_records
from mean7_table60_archive_science import checkpoint as water_checkpoint,table
from mean7_constituents61_archive_science import scalar,geometry
from datetime import date
F=struct.Struct('<8s12i64s64s64s64sddi')
from mean7_constituents61_native_law_science import law
from initial_profile_age_ledger import read as age_ledger
from original_output_files import compare
H=lambda b:hashlib.sha256(b).hexdigest()


class Sources:
 def __init__(self,stores,roots):
  self.stores=stores;self.roots={p.replace('\\','/').rstrip('/'):v for p,v in roots.items()}
  self.names={key+'/'+n:pin for key,store in stores.items() for n,pin in store.names.items()}
 def get(self,name):
  key,relative=name.split('/',1);return self.stores[key].get(relative)
 def absolute(self,path):
  path=path.replace('\\','/')
  for root,prefix in sorted(self.roots.items(),key=lambda v:-len(v[0])):
   if path==root:return prefix
   if path.startswith(root+'/'):return prefix+'/'+path[len(root)+1:]
  raise AssertionError('No explicit retained source for original absolute path: '+path)



def checkpoint(raw, meta, parameters, inputs, day, public_source_sha=None):
    n = meta['project']['nodes']
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert sorted(z.namelist()) == ['checkpoint.json', 'macro.bin', 'result.end']
        m = json.loads(z.read('checkpoint.json'))
        expected = meta['binding']
        if public_source_sha is not None:
            expected = {**expected, 'external_daily': dict(version=1, source_sha256=public_source_sha,
                        coupling_id='mean7-thermal-boundary65', forcing='original-project')}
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
    assert integer(at) == kind and len(records[at+1]) == 8*n and integer(at+2) == int(scalar(swp,'SWDRA'))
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



class Bytes:
 def __init__(self,a,prefix):self.a=a;self.prefix=prefix
 def __truediv__(self,name):return Bytes(self.a,self.prefix+'/'+name)
 def read_bytes(self):return self.a.get(self.prefix)


def positive(a,profile,input_prefix,target):
 raw=a.get(profile+'/RESULT.json');q=json.loads(raw);assert q['status']=='NEW_THERMAL_BOUNDARY65_MEAN7_FOURDAY_DAILY_PREFIX_CONSTITUENT_FULL_NATIVE_COLD_AND_OUTPUT_PASS_ADDITIONAL_INTERFACE_SCIENCE_PENDING' and q['days']==4
 build=a.absolute(q['bundle']);br=a.get(build+'/BUILD.json');meta=json.loads(br)
 assert H(br)==q['actual_BUILD_sha256'] and meta['inputs']==q['input_inventory']
 convergence=q['convergence'];assert convergence['status']=='ACTUAL_ORIGINAL_CONVERGENCE_DIAGNOSTICS_NO_FALLBACK' and convergence['unconverged_continuations']==0 and convergence['files']
 for item in convergence['files']:
  body=a.get(a.absolute(item['path']));assert H(body)==item['sha256'] and b'No convergence was reached' not in body
 inputs={n:a.get(input_prefix+'/'+n) for n in meta['inputs']}
 assert {n:H(b) for n,b in inputs.items()}==meta['inputs']
 for name,pin in meta['identity']['donor_generated'].items():assert H(a.get(build+'/'+name))==pin
 suffix='.exe' if 'Windows' in meta.get('platform','') else ''
 # Executable spelling is taken from the actual retained names, not a
 # platform label inferred from the observer's current operating system.
 for role in ('donor','kernel'):
  candidates=[build+'/day_'+role+s for s in ('','.exe') if build+'/day_'+role+s in a.names]
  assert len(candidates)==1 and H(a.get(candidates[0]))==meta['executable_sha256'][role]
 kind=q['actual_switches']['SWSOLU'];parameters=table(inputs['Kavg_Szymkiewicz_0001_0034.unf'])
 target.mkdir();full=target/'profile';materialize(a,profile,full)
 (full/'trajectory/original/donor.stdout').write_bytes(a.get(profile+'/trajectory/original/donor.stdout'))
 daily=rows(a.get(profile+'/trajectory/daily.jsonl'));assert len(daily)==4
 maximum=prefix_max=total=Decimal(0);chemical=chemical_prefix=Decimal(0);flows=[Decimal(0)]*6
 with localcontext() as ctx:
  ctx.prec=100
  for day,r in enumerate(daily,1):
   assert r['day']==day and r['committed'] is True
   if day>1:assert r['stock_start_cm']==daily[day-2]['stock_end_cm']
   error=sum(r['stock_start_cm'])-sum(r['stock_end_cm'])+sum(r['external_flux_cm'][:7])-sum(r['external_flux_cm'][7:])
   total+=error;maximum=max(maximum,abs(error));prefix_max=max(prefix_max,abs(total))
   assert max(abs(error),abs(total),abs(r['kernel_residual_cm']))<=Decimal('1e-10')
   if kind==1:
    ledger=r['solute_ledger_mg_cm2'];first,last=r['solute_start_mg_cm2'],r['solute_end_mg_cm2']
    error=last-first-sum(ledger[2:5])+sum(ledger[5:8]);chemical=max(chemical,abs(error))
    flows=[x+y for x,y in zip(flows,ledger[2:8])]
    prefix=last-daily[0]['solute_start_mg_cm2']-sum(flows[:3])+sum(flows[3:]);chemical_prefix=max(chemical_prefix,abs(prefix))
    assert max(abs(error),abs(prefix),abs(last-ledger[0]))<=Decimal('1e-10')
    assert q['actual_switches']['SWHEA']==1
    if int(scalar(inputs['swap.swp'],'SWDC')):assert ledger[6]>0
    else:assert ledger[6]==0
 checkpoints={day:checkpoint(a.get(profile+'/trajectory/accepted-column-1-day-'+str(day)+'.zip'),meta,parameters,inputs,day) for day in (1,2,4)}
 cold=rows(a.get(profile+'/own-cold-2/daily.jsonl'))
 canonical=lambda r:{k:v for k,v in r.items() if k!='revision'}
 assert list(map(canonical,cold))==list(map(canonical,daily[2:4]))
 endpoint=checkpoint(a.get(profile+'/own-cold-2/accepted-column-1-day-4.zip'),meta,parameters,inputs,4)
 assert endpoint['native']==checkpoints[4]['native'] and endpoint['end']==checkpoints[4]['end']
 output=compare(full/'trajectory/original',full/'own-cold-2/original',meta['identity']['original_output'],2,4,meta['project']['start_date']);assert output
 age=None
 if kind==2:
  initial=next(tuple(map(float,line.split()[1:])) for line in a.get(profile+'/trajectory/original/donor.stdout').decode().splitlines() if line.startswith('HYBRID_AGE_CUMULATIVE '))
  age=age_ledger([json.loads(v) for v in a.get(profile+'/trajectory/daily.jsonl').splitlines()],initial)
 elif kind==1:
  assert daily[0]['solute_start_mg_cm2']>0
  if any(r['drainage_outward_cm']>0 or r['bottom_outward_cm']>0 for r in daily):assert any(r['solute_ledger_mg_cm2'][5]>0 or r['solute_ledger_mg_cm2'][4]<0 for r in daily)
 return dict(report=dict(status='INDEPENDENT_RETAINED_THERMAL_BOUNDARY65_WATER_CONSTITUENT_FULL_NATIVE_COLD_AND_ORIGINAL_OUTPUT_PASS',
             actual_model_producer=q['actual_source'],actual_BUILD_sha256=H(br),profile_result_sha256=H(raw),
             daily_water_max_cm=str(maximum),every_prefix_water_max_cm=str(prefix_max),
             daily_CDE_max_mg_cm2=str(chemical),every_prefix_CDE_max_mg_cm2=str(chemical_prefix),AGE=age,
             checkpoints=[v['observation'] for v in checkpoints.values()]+[endpoint['observation']],
             exact_complete_native_cold=True,original_output=output,compiler_executions=0,model_executions=0),
             inputs=inputs,meta=meta,checkpoints=checkpoints,daily=[json.loads(v) for v in a.get(profile+'/trajectory/daily.jsonl').splitlines()],profile=q,build=build)


def native(a,input_prefix,build_prefix,profile_prefix,witness_prefix):
    inputs,build,profile,witness=(Bytes(a,p) for p in (input_prefix,build_prefix,profile_prefix,witness_prefix))
    br=(build/'BUILD.json').read_bytes();meta=json.loads(br)
    pr=(profile/'RESULT.json').read_bytes();prior=json.loads(pr)
    wr=(witness/'RESULT.json').read_bytes();q=json.loads(wr)
    assert q['status']=='REAL_ORIGINAL_RESTORED_THERMAL_BOUNDARY65_HYDRAULIC_MATRIX_WITNESS_PASS_ZERO_MODEL_DAYS'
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
    block=text[begin:end];assert H(block.encode('cp1252'))=='d4830c4e242732052b3013718c215611cba74e590ebb1a68e1c46a61d11e40a9';assert 'HYBRID_DAY_RETURN' not in block and 'call mean7_input_witness(witness_unit)' in block
    inverse=text[:begin]+text[end:]
    inverse=inverse.replace('use MOD_grid, only: numnod,dz,layer,disnod','use MOD_grid, only: numnod',1)
    inverse=inverse.replace('use Variables, only: t1900, flrunend, h, gwl, qbot,theta,k,kmean,dimoca,q,volact,swbotb\nuse MOD_swap_base,only:swmacro,swsolu,swdra,swhea,swcalt\nuse MOD_SoilTemperature,only:tsoil\nuse MOD_Kavg_Szym,only:mean7_input_witness','use Variables, only: t1900, flrunend, h, gwl, qbot',1)
    assert inverse==base
    linked=q['actual_linked_objects'];identity=meta['identity']
    assert {name:linked[name]['sha256'] for name in identity['donor_objects']}==identity['donor_objects']
    for name,item in linked.items():
        assert H(a.get(a.absolute(item['path'])))==item['sha256']
        if name not in identity['donor_objects']:assert a.absolute(item['path'])==build_prefix+'/'+name
    assert H(a.get(a.absolute(q['commands'][0]['command'][-1])))==q['probe_object_sha256']
    assert H(a.get(a.absolute(q['commands'][1]['command'][2])))==q['probe_executable_sha256']
    assert H(a.get(a.absolute(q['commands'][1]['command'][-1])))==q['ttutil_library_sha256']==meta['identity']['ttutil_library']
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
    return dict(independent_reader_sha256=H(Path(__file__).read_bytes()),status='INDEPENDENT_THERMAL_BOUNDARY65_REAL_NATIVE_HYDRAULIC_CARRY_MATRIX_AND_CONSTITUENT_LAWS_PASS',actual_model_producer=q['actual_model_producer'],actual_observer=q['actual_observer'],actual_BUILD_sha256=H(br),witness_result_sha256=H(wr),observations=obs,physical_model_days_this_read=0,compiler_executions_this_read=0,canonical_admission=False)

