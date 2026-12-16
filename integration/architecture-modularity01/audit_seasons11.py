"""Audit complete annual crop/root/heat records, actual cold and original reference."""
import argparse
import csv
from datetime import date,timedelta
import hashlib
import json
import math
from pathlib import Path
import sys
import traceback
import zipfile

from native_season_witness11 import water_rows

H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--opt',choices=('O0','O2'))
    a=p.parse_args();out=a.output;out.mkdir();w=a.work
    report=dict(status='RUNNING',contexts={},scope='Original Ruurlo Grass1980-1984 annual windows; numerical and valid manufactured analytical heat, no whole1827 CLI speed or general crop/field admission')
    def save():(out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n')
    def read_rows(path):return [json.loads(s) for s in path.read_text().splitlines()]
    def image(path):
        with zipfile.ZipFile(path) as z:return {n:z.read(n) for n in ('result.end','macro.bin')}
    states={};annual=[];save()
    try:
        for opt in ((a.opt,) if a.opt else ('O0','O2')):
            root=w/('arch-mod11-season-'+opt)
            for mode in ('numeric','analytic'):
                hot=root/('numeric-native-warm04' if opt=='O0' and mode=='numeric' else 'numeric-native03' if mode=='numeric' else 'analytic-native-warm01')
                standard=root/('reference-'+mode+'-native01')
                warm=json.loads((hot/'SEASON_ROWS.json').read_text());reference=json.loads((standard/'SEASON_ROWS.json').read_text())
                normal_standard=standard;normal_reference=reference;reference_role='normal default route'
                if opt=='O0' and mode=='analytic':
                    # Do not mask the mixed-opt default difference with a tolerance.
                    # Both counterfactuals use the literal same original source,
                    # and each must match its actual actor exactly, for every day.
                    for selected_opt,expected in [('O0',warm),('O2',normal_reference)]:
                        control=root/('reference-analytic-temperature-'+selected_opt+'-native02')
                        record=json.loads((control/'REPORT.json').read_text())
                        assert record['status']=='ACTUAL_NATIVE_SEASON_INTERVAL_WITNESS_PASS'
                        assert record['original_temperature_control']['flags'][0]=='-'+selected_opt
                        assert not record['original_temperature_control']['BUILD_rebound']
                        assert json.loads((control/'SEASON_ROWS.json').read_text())==expected,(selected_opt,'Original owner compile causal control differs')
                    assert warm['grid_cm']==normal_reference['grid_cm']
                    assert [{k:v for k,v in r.items() if k!='temperature_C'} for r in warm['rows']]==[{k:v for k,v in r.items() if k!='temperature_C'} for r in normal_reference['rows']]
                    standard=root/'reference-analytic-temperature-O0-native02'
                    reference=json.loads((standard/'SEASON_ROWS.json').read_text())
                    reference_role='literal original temperature owner at matching O0; mixed provider O2 separately reproduced exactly'
                assert warm==reference,(opt,mode,'Original same-opt daily crop/heat differs')
                rows=warm['rows'];states[(opt,mode)]=warm
                assert [r['day'] for r in rows]==list(range(1,1828))
                assert {r['crop'] for r in rows}=={1,2,3,4,5}
                original_water=water_rows(hot/'native.stdout',113,1e-10)
                default_water=water_rows(standard/'native.stdout',113,1e-10)
                assert original_water==default_water
                assert original_water==water_rows(normal_standard/'native.stdout',113,1e-10)
                chain=root/(mode+'-annual01');chain_report=json.loads((chain/'REPORT.json').read_text())
                assert chain_report['status']=='ACTUAL_FIVE_COMPLETE_ANNUAL_COLD_SEASONS_PASS'
                accepted=read_rows(chain/'ALL_DAYS.jsonl');assert len(accepted)==1827
                for observed,accepted_day in zip(original_water,accepted):
                    assert all(observed[k]==accepted_day[k] for k in observed),(opt,mode,observed['day'],'Public water differs')
                cold_reports=[];start=366
                for year,end in zip(range(1981,1985),(731,1096,1461,1827)):
                    cold=root/(mode+'-cold-state-'+str(year))
                    record=json.loads((cold/'REPORT.json').read_text());assert record['status']=='ACTUAL_NATIVE_SEASON_INTERVAL_WITNESS_PASS'
                    cold_rows=json.loads((cold/'SEASON_ROWS.json').read_text())
                    assert cold_rows['grid_cm']==warm['grid_cm']
                    assert cold_rows['rows']==rows[start:end],(opt,mode,year,'Daily cold crop/root/temperature differs')
                    assert read_rows(cold/'WATER_ROWS.jsonl')==original_water[start:end]
                    cold_reports.append(dict(year=year,days=end-start,report_sha256=H(cold/'REPORT.json')));start=end
                for year,end in zip(range(1980,1985),(366,731,1096,1461,1827)):
                    checkpoint=root/(mode+'-year1/actual')/f'accepted-column-1-day-{end}.zip' if year==1980 else chain/str(year)/f'accepted-column-1-day-{end}.zip'
                    native=image(checkpoint)
                    for n,ext in [('result.end','end'),('macro.bin','bin')]:
                        assert native[n]==(hot/'actual'/f'witness-day-{end}.{ext}').read_bytes(),(opt,mode,year,n)
                    baseline=(standard/'actual'/f'witness-day-{end}.end').read_bytes()
                    assert native['result.end']==baseline,(opt,mode,year,'Default native end differs')
                    body=native['macro.bin'];offset=body.index(b'S5PVT010')
                    assert body.count(b'S5PVT010')==1
                    assert body[:offset]==(standard/'actual'/f'witness-day-{end}.bin').read_bytes(),(opt,mode,year,'Default preexisting native differs')
                    subset=[r for r in rows if (date(1980,1,1)+timedelta(days=r['day']-1)).year==year]
                    assert len(subset)==(366 if year in (1980,1984) else 365)
                    assert all(r['crop']==year-1979 for r in subset)
                    annual.append(dict(opt=opt,mode=mode,year=year,days=len(subset),lai_min=min(r['lai'] for r in subset),lai_max=max(r['lai'] for r in subset),root_min_cm=min(r['root_depth_cm'] for r in subset),root_max_cm=max(r['root_depth_cm'] for r in subset),cohorts_max=max(r['cohorts'] for r in subset),surface_temperature_min_C=min(r['temperature_C'][0] for r in subset),surface_temperature_max_C=max(r['temperature_C'][0] for r in subset),annual_native_sha256=hashlib.sha256(body).hexdigest()))
                oracle_max=0.0
                if mode=='analytic':
                    for row in rows:
                        expected=[9+10*math.sin(math.pi/2+(2*math.pi/365)*(row['day_of_year']-180)+z/150)*math.exp(z/150) for z in warm['grid_cm']]
                        oracle_max=max(oracle_max,max(abs(x-y) for x,y in zip(expected,row['temperature_C'])))
                    assert oracle_max<=1e-12
                late=root/(mode+'-late-owner01');external=root/(mode+'-external-year02')
                assert json.loads((late/'REPORT.json').read_text())['status'] in ('ACTUAL_LATE_SEASON_OWNER_REFUSAL_ROLLBACK_INDEPENDENT_RETRY_PASS','ACTUAL_OWNER_ROLLBACK_ENGINE_REFUSAL_AND_INDEPENDENT_RETRY_PASS')
                ext=json.loads((external/'REPORT.json').read_text());assert ext['status']=='ACTUAL_ANNUAL_PUBLIC_ROLLBACK_RETRY_REPEATED_COLD_PASS'
                assert len(ext['requests'])==4 and all(e['seconds']<20 for e in ext['requests'])
                (out/(opt+'-'+mode+'-WATER.jsonl')).write_text(''.join(json.dumps(r)+'\n' for r in original_water))
                report['contexts'][opt+'-'+mode]=dict(days=1827,years=5,nodes=113,daily_crop_root_heat_fields_default_exact=True,daily_water_and_public_annual_chain_exact=True,
                    actual_full_daily_cold_fields_exact=cold_reports,complete_annual_native_exact=True,all_preexisting_same_opt_original_native_bytes_exact=True,reference_role=reference_role,
                    normal_default_daily_temperature_exact=warm==normal_reference,
                    max_independent_water_residual_cm=max(abs(r['independent_residual_cm']) for r in original_water),analytic_formula_max_error_C=oracle_max if mode=='analytic' else None,
                    actual_late_owner_refusal_rollback_independent_retry=True,actual_public_external_discard_retry_and_repeated_cold=True,actual_public_requests_under20s=True,
                    physical_compile_eligibility='EMITTED_SOURCE_PRESERVATION11, BUILD_OTHER11 and per-host actual M8 source emission',no_fresh_shared_core187_or_whole1827_CLI_PASS_claim=True);save()
        if not a.opt:
            for mode in ('numeric','analytic'):assert states[('O0',mode)]==states[('O2',mode)],('Crossopt daily fields differ',mode)
        with (out/'ANNUAL_COVERAGE11.csv').open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(annual[0]));writer.writeheader();writer.writerows(annual)
        report.update(status='ACTUAL_FULL_ANNUAL_SEASON_CROP_ROOT_HEAT_ROLLBACK_COLD_REFERENCE_AUDIT_PASS',cross_optimization_all_daily_crop_root_heat_exact=True if not a.opt else None,
                      analytic_oracle='Pinned original T_anal closed form, all113x1827 values per opt; supplemental1e-12C equation check, with strict original reference equality as primary oracle')
    except Exception as error:
        report.update(status='ACTUAL_FAILURE_RETAINED',error=repr(error),traceback=traceback.format_exc());raise
    finally:save()
    print(report['status'])


if __name__=='__main__':main()
