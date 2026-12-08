"""Read exact accepted B0/B1 sources; no runtime/physics qualification from grep."""
import argparse,hashlib,io,json,pathlib,re,subprocess,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2]
BASE='a1b92baadcd1df91963de3ce7c1afd7aa0061ab0'
ARCHIVE_SHA='1a2d798994c2990b397f9349317e3a26f40662fbcff55c9ea484dd638af45151'
B112_MANIFEST='5bab54598c3519c1b1f2f313431ba0947f39c9673eb1fbc7eec719477f9f2d0e'
H=lambda b:hashlib.sha256(b).hexdigest()
def manifest(data):return ''.join(f'{H(v)}  {len(v):8d}  SWAP/{k}\n' for k,v in sorted(data.items())).encode('ascii')
def meteo_block(body):
    lines=body.decode('cp1252').replace('\r\n','\n').splitlines(keepends=True)
    starts=[i for i,line in enumerate(lines) if line.strip()=='! snow: determine whether the precipitations falls as rain or snow']
    assert len(starts)==1;begin=starts[0]
    end=next(i for i in range(begin+1,len(lines)) if lines[i].strip()=='else if (swmetdetail == 1) then')
    return ''.join(lines[begin:end])
def audit(source_root,archive):
    assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
    data={p.name:p.read_bytes() for p in source_root.iterdir() if p.is_file()}
    assert len(data)==63 and H(manifest(data))==B112_MANIFEST
    assert sum(map(len,data.values()))==1886750
    raw=archive.read_bytes();assert H(raw)==ARCHIVE_SHA;z=zipfile.ZipFile(io.BytesIO(raw))
    assert z.testzip() is None
    original={n:z.read('SWAP/'+n) for n in ('snow.f90','temperature.f90','MOD_meteo.f90')}
    assert data['snow.f90']==original['snow.f90'] and data['temperature.f90']==original['temperature.f90']
    block=meteo_block(data['MOD_meteo.f90']);assert block==meteo_block(original['MOD_meteo.f90'])
    lines=data['swap.f90'].decode('cp1252').splitlines()
    def locate(pattern):
        hits=[i for i,line in enumerate(lines) if re.search(pattern,line.split('!',1)[0],re.I)]
        assert len(hits)==1,(pattern,hits);return hits[0]
    positions={
        'daily_snow':locate(r'if\s*\(swsnow\s*==\s*1\s*\.and\.\s*fldaystart\)\s*call\s+snow\(2,'),
        'inner_water_retry':locate(r'do\s+while\(fldtreduce\)'),
        'accepted_water':locate(r'call\s+soilwater\(3\)'),
        'integral3':locate(r'call\s+integral\(3\)'),
        'thermal_step':locate(r'call\s+soiltemperature\(2\)'),
        'clock3':locate(r'call\s+timecontrol\(3\)'),
    }
    assert list(positions.values())==sorted(positions.values())
    records={k:dict(line=i+1,text=lines[i].strip()) for k,i in positions.items()}
    snow=data['snow.f90'].decode('cp1252').replace('\r\n','\n')
    assert re.search(r'tsoil1\s*>\s*0\.5d0\s*\.AND\.\s*ssnow\s*<\s*1\.0d-6\s*\.AND\.\s*gsnow\s*>\s*0\.0d0',snow)
    assert 'if (ssnow > 1.d-6) then' in block and 'snrai = 0.d0' in block
    thermal=data['temperature.f90'].decode('cp1252').splitlines()
    thermal_terms={}
    for token in ('Rosnw     = 170.d0','heaconsnw = 2.86d-6 * 864.d0 * Rosnw**2',
                  'dzsnw     = ssnow / 0.17d0','TeTop = (Tsoil(1) + apar*tav) / (1.d0+apar)'):
        hits=[i for i,line in enumerate(thermal) if line.strip()==token];assert len(hits)==1
        thermal_terms[token]=hits[0]+1
    native=data['swapoutput.f90'].decode('cp1252').splitlines()
    native_rows={}
    for token in ('call my_rwsint(unit_ini, rw, sw_value, "SWSNOW")',
                  'call my_rwsdou(unit_ini, rw, ssnow, "SSNOW")',
                  'call my_rwsdou(unit_ini, rw, slw, "SLW")'):
        hits=[i for i,line in enumerate(native) if line.strip()==token];assert len(hits)==1
        native_rows[token]=hits[0]+1
    return dict(schema='SWAP5_ENERGY28_ORIGINAL_DAILY_SNOW_THERMAL_SOURCE_DISCOVERY_V1',
        role='SOURCE_ONLY_NOT_RUNTIME_REACHABILITY_OR_APPLICATION_ENERGY_QUALIFICATION',
        actual_method_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),
        source_baseline=BASE,original_archive_sha256=ARCHIVE_SHA,accepted_B1_12_manifest_sha256=B112_MANIFEST,
        original_snow_SHA256=H(original['snow.f90']),original_temperature_SHA256=H(original['temperature.f90']),
        B1_snow_and_temperature_byte_identical_to_B0=True,
        B1_daily_snow_classification_normalized_literal=True,daily_classification_block_sha256=H(block.encode()),
        original_call_order=records,original_snow_outside_inner_water_retry=True,
        source_conditional_note='With the same prior small SSNOW, original daily classification sets SNRAI=0 before the warm-soil bypass. Generic component-positive SNRAI in that bypass is not thereby proved reachable in this daily application.',
        original_B1_snow_boundary_terms_and_lines=thermal_terms,
        original_B1_boundary_is_not_the_E27_isothermal_contact=True,
        original_native_stock_fields_and_lines=native_rows,
        new_pending_and_cumulative_heat_owner_not_provided_by_stock_fields=True,
        new_model='original-daily-isothermal-snow-warm-soil-energy28-v1',
        initial_application_contact_scope='INSULATED_G_ZERO_ONLY',
        original_B1_numerical_correction_justified=False,
        full_snow_application_qualified=False,whole_SWAP_energy_qualified=False,
        historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,
        compiler_executions=0,model_executions=0,old_qualified_periods_repeated=0,excluded_pair_actual_selections=0)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source-root',type=pathlib.Path,required=True)
    p.add_argument('--archive',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True)
    a=p.parse_args();r=audit(a.source_root,a.archive);a.output.write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({k:v for k,v in r.items() if k not in ('original_call_order','original_B1_snow_boundary_terms_and_lines','original_native_stock_fields_and_lines')}))
