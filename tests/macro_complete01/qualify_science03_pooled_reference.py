"""Bind the final experimental reference postimage to actual selected evidence."""
import json
from pathlib import Path
from run_science03 import REPO,RECORD,sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-reference'
def load(p):return json.loads(Path(p).read_text())
def run():
    independent=load(RAW/'independent-audit.json');paths=load(ROOT/'pooled-contact-path/audit.json')
    variants={};columns={};refusals={};seconds=[]
    for opt in ('O0','O2'):
        r=load(RAW/f'{opt}-result.json');variants[opt]=r
        assert sha(RAW/f'{opt}-result.json')==independent['input_records'][opt]['sha256']
        for e in r['fresh_objects']:
            assert sha(REPO/e['original_source'])==e['source_sha256']==sha(e['source'])
            assert sha(e['object'])==e['object_sha256']
        for key,t in r['runs'].items():
            assert t['returncode']==t['cold']['returncode']==0 and t['stdout']==t['cold']['stdout']
            seconds += [t['seconds'],t['cold']['seconds']]
            column=next(l.split() for l in t['stdout'].splitlines() if l.startswith('REFERENCE_COLUMN'))
            cut=next(l.split() for l in t['stdout'].splitlines() if 'REFERENCE_FULL_WORK_REFUSAL' in l)
            assert column[-2:]==['T','F'] and int(column[2])<=20000 and int(column[3])==6
            assert int(cut[2])==int(cut[1])+1
            columns[opt+'-'+key]=dict(work=int(column[2]),reference=float(column[4]),inner_allowance=float(column[5]))
            refusals[opt+'-'+key]=dict(cap=int(cut[1]),used=int(cut[2]))
        gamma=load(ROOT/'pooled-geometry-integral'/f'{opt}-result.json')
        assert gamma['trial']['returncode']==0 and len(gamma['independent_audit'])==7
        seconds.append(gamma['trial']['seconds'])
        assert 'PATH_POINT_WINDOW_CONDITIONING_PASS' in load(ROOT/'pooled-contact-path'/f'{opt}-result.json')['trial']['stdout']
    assert max(seconds)<20
    assert all(variants['O0']['runs'][k]['stdout']==variants['O2']['runs'][k]['stdout'] for k in variants['O0']['runs'])
    gamma0=load(ROOT/'pooled-geometry-integral/O0-result.json');gamma2=load(ROOT/'pooled-geometry-integral/O2-result.json')
    assert gamma0['trial']['stdout']==gamma2['trial']['stdout']
    assert gamma0['independent_audit']==gamma2['independent_audit']
    points=independent['points'];assert len(points)==48 and independent['point_allowances_contain_independent_error']
    windows=sum(c['direct_point_windows'] for c in paths['profiles']['O0']['cases'])
    result=dict(status='SELECTED_SCHEMA3_BIRTH_DEATH_REFERENCE_PASS_O0_O2_WITH_EXPLICIT_OUTER_UNCERTAINTY',
        source_base_commit='3ec202b7abe8e00bed9b2e231f9c37c0ff1de059',
        sources={str(p.relative_to(REPO)):sha(p) for p in (REPO/'src/process/macropore').glob('mod_macropore_pooled*.f90')},
        original_native_schema3_sha256=variants['O0']['input_sha256'],point_checks=len(points),exact_fraction_direct_windows=windows,
        independent=independent,paths=paths,gamma=gamma0['independent_audit'],columns=columns,genuine_source_work_refusals=refusals,
        native_components={k:dict(sha256=t['component_sha256'],cold_exact=True) for k,t in variants['O0']['runs'].items()},
        maximum_native_route_seconds=max(seconds),reference_units='dimensionless volumetric theoretical reference; equivalent water depth requires multiplication by fixed matrix reference volume',
        record_paths={label:dict(path=str(p),sha256=sha(p)) for label,p in (
            ('O0',RAW/'O0-result.json'),('O2',RAW/'O2-result.json'),('paths',ROOT/'pooled-contact-path/audit.json'),
            ('GammaO0',ROOT/'pooled-geometry-integral/O0-result.json'),('GammaO2',ROOT/'pooled-geometry-integral/O2-result.json'))},
        precursor='Old real64 inner integration genuinely exhausted work/refused precision. New real128 Gamma16 retains actual law/tolerance/caps. Failed direct probe001 expected precision for an input rounded to exactly zero void; corrected test uses resolvable2^-110, raw failure preserved.',
        bounds='Inner age integration and event-time guards conditional on real128/libquadmath arithmetic. No formal IEEE/libm proof. Independent mpmath spatial estimates are not universal interval enclosures.',
        prescribed_geometry_cycle=True,actual_coupled_physical_cycle_qualified=False,outer_spatial_error_qualified=False,
        schema3_FMR_restart_admitted=False,current198_runtime_integration=False,production_default_changed=False,
        model_period_invocations=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'],windows,'windows',len(points),'points',max(c['work'] for c in columns.values()),'maximum column work')

if __name__=='__main__':run()
