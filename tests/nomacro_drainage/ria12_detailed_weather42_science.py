"""Independent original budgets, exact cold state and active-RIA native payload."""
import hashlib,io,json,re,subprocess,zipfile
from pathlib import Path
from decimal import Decimal,localcontext
from historical_tspack_archive_science import ledger
from original_output_files import compare
from ria12_active_native_layout import CODECS,LEGACY_CODECS
from ria12_detailed_weather42_layout import layout,summary

SHA=lambda b:hashlib.sha256(b).hexdigest()
R=Path(__file__).resolve().parents[2]


def observe(profile,compiled,inputs):
    if hasattr(profile,'store'):
        from explicit_bottom9_archive_science import ReadView
        profile=ReadView(profile.store,profile.path)
    q=json.loads((profile/'RESULT.json').read_bytes())
    assert q['status']=='ACTUAL_DETAILED_WEATHER_RIA12_PHYSICAL_NATIVE_COLD_PASS_NOT_ADMITTED'
    assert q['days']==35 and len(q['cold'])==3
    item=q['selected'];assert item['active_constitutive'] and item['models']==[12,12]
    codec=(CODECS if item.get('native_semantic_version',1)==2 else LEGACY_CODECS)[item['kind']];chemical=item['kind']=='cde'
    meta=json.loads((compiled/'BUILD.json').read_bytes());assert SHA((compiled/'BUILD.json').read_bytes())==q['actual_BUILD_sha256']
    assert meta['inputs']==dict(q['input_inventory'])
    domain=meta['identity']['original_output']['implicit_ria12_state']
    assert domain['native_codec'].encode()==codec and domain['implicit']==item['implicit'] and domain['mean']==item['mean']
    assert domain['HeatOn']==item['HeatOn'] and domain['VaporCond']==item['VaporCond']
    for name,digest in q['input_inventory']:assert SHA((inputs/name).read_bytes())==digest
    for name,digest in meta['identity']['donor_generated'].items():assert SHA((compiled/name).read_bytes())==digest
    assert '-'+q['optimization'] in meta['identity']['kernel_flags']
    rows,budgets=ledger((profile/'trajectory/daily.jsonl').read_bytes(),0,35,chemical)
    with localcontext() as context:
        context.prec=80
        flow=[sum(row['external_flux_cm'][i] for row in rows) for i in range(16)]
        total=sum(rows[0]['stock_start_cm'])-sum(rows[-1]['stock_end_cm'])+sum(flow[:7])-sum(flow[7:])
        if item['heat']==0:assert abs(total)<Decimal('1e-10'),'Original NoHeat full-period water criterion'
    starts=re.findall(r'(?m)^\s*TSTART\s*=\s*(\d{4}-\d{2}-\d{2})\s*(?:!.*)?$',(inputs/'swap.swp').read_bytes().decode('cp1252'));assert len(starts)==1
    cold=[];native_parameters=None;fixed_cache=None;nodes=domain.get('nodes',None)
    # Parse the original grid directly for both real paths and immutable ZIP
    # views. Archive reading must not project a filesystem project or HEAD.
    body=(inputs/'swap.swp').read_bytes().decode('cp1252')
    tables=re.findall(r'(?mi)^\s*ISUBLAY\s+ISOILLAY\s+HSUBLAY\s+NCOMP\s*\n(.*?)^\* End of table',body,re.S)
    assert len(tables)==1
    grid=[line.split('!')[0].split() for line in tables[0].splitlines() if line.split('!')[0].strip()]
    assert grid and all(len(row)==4 and re.fullmatch(r'[+]?[0-9]+',row[3]) and int(row[3])>0 for row in grid)
    nodes=sum(int(row[3]) for row in grid);assert 1<=nodes<=1000
    if not hasattr(inputs,'store'):
        from explicit_bottom9_runtime import m
        project=m.e.load(inputs,original_output=True,time_step_policy=q['time_step_policy']);assert nodes==project.nodes
    for low,high in [(1,3),(15,17),(33,35)]:
        values,control=ledger((profile/f'own-{low}/daily.jsonl').read_bytes(),low,high,chemical)
        for revision,(actual,expected) in enumerate(zip(values,rows[low:high]),1):
            assert set(actual)==set(expected) and actual['revision']==revision and expected['revision']==expected['day']
            assert all(actual[k]==expected[k] for k in actual if k!='revision')
        native={}
        with zipfile.ZipFile(io.BytesIO((profile/f'trajectory/accepted-column-1-day-{high}.zip').read_bytes())) as warm,zipfile.ZipFile(io.BytesIO((profile/f'own-{low}/accepted-column-1-day-{high}.zip').read_bytes())) as restarted:
            for name in ['macro.bin','result.end']:
                raw=warm.read(name);assert raw==restarted.read(name);native[name]=SHA(raw)
            actual=layout(warm.read('macro.bin'),item,nodes)
            from datetime import date
            epoch=(date.fromisoformat(starts[0])-date(1899,12,31)).days
            assert actual['weather_clock']==epoch+high and actual['weather_memory']==[float(v) for v in rows[high-1]['weather_root_memory']]
            def switch(key):
                values=re.findall(r'(?mi)^\s*'+key+r'\s*=\s*(\d+)\b',body);assert len(values)==1;return int(values[0])
            version=42 if q['time_step_policy']=='original-adaptive-day-seed-v1' else 43
            assert actual['weather_domain']==[version,nodes,switch('SWMETDETAIL'),switch('SWRAIN'),0,2,1,6]
            if native_parameters is None:native_parameters=actual['parameter_bits'];fixed_cache=actual['fixed_cache']
            assert actual['parameter_bits']==native_parameters and actual['fixed_cache']==fixed_cache
        output=compare(profile/'trajectory/original',profile/f'own-{low}/original',meta['identity']['original_output'],low,high,starts[0]);assert output
        cold.append(dict(first=low,last=high,budgets=control,all_physical_fields_exact=True,complete_native_exact=native,active_native_layout=summary(actual),original_user_output_exact=output))
    return rows,dict(status='ACTUAL_ACTIVE_RIA_FULL35_INDEPENDENT_BUDGET_COLD_NATIVE_PASS_NOT_ADMITTED',case=q['case'],optimization=q['optimization'],actual_science_observer=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),actual_science_controller_sha256=SHA(Path(__file__).read_bytes()),actual_trajectory_observer=q['actual_source'],actual_binary_producer=q['actual_binary_producer_source'],actual_raw_profile_sha256=SHA((profile/'RESULT.json').read_bytes()),budgets=budgets,full_period_water_residual_cm_measured=str(total),NoHeat_original_full_period_water_limit_cm='1e-10' if item['heat']==0 else None,new_thermal_global_water_limit_invented=False,cold=cold,original_input_inventory=meta['inputs'],native_codec=codec.decode(),runtime_canonical_admission=False)
