"""Exact private/integrated owners and selected native scientific regression gates."""
import json,zlib
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from run_science03_arrival_cold import sealed
from audit_science03_time_refine import inventory,endpoint
ROOT=PREVIOUS.parent;RAW=ROOT/'locator-integrated19'
def load(p):return json.loads(Path(p).read_text())
def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));private=load(ROOT/'past-darcy-coupled19'/(opt+'-adjacent-receipt-diagnostic.json'))
        assert r['status']=='REFINED_OWN_FMR_AND_COLD_EXACT' and r['steps']==16
        assert all(x['returncode']==0 and x['seconds']<20 for x in r['runs'])
        files={};folder=Path(r['folder'])
        for mode,run,pold in zip(('write','read'),r['runs'],(private['native'],private['reader'])):
            assert run['stdout']==pold['stdout']
            lines=lambda x:[l for l in x['stderr'].splitlines() if l.lstrip().startswith('MATERIAL_INTERVAL_DIAGNOSTIC')]
            assert lines(run)==lines(pold)
            for p in (folder/mode).glob('*.bin'):
                baseline=Path(private['folder'])/(('read/'+p.name) if mode=='read' else p.name)
                data=p.read_bytes();assert baseline.read_bytes()==data and zlib.crc32(data[:-4])==int.from_bytes(data[-4:],'little');files[mode+'/'+p.name]=sha(p)
        assert files['write/final.bin']==files['read/final.bin']==r['final_sha256']
        assert files['write/step003.bin']=='1b4fea83d3e82e9688078df4b36dd356e4faaa501b9e617f1e431cc2d1821fba'
        rows=inventory(r['runs']);old=load(ROOT/'past-darcy-coupled19/audit.json')['profiles'][opt];assert rows==old['inventory']
        assert endpoint(r)==old['endpoint']
        controls={}
        for action,key in [('static-cold','raw/grown-interval/legacy-FMR/'),('grown-cold','raw/grown-cold/')]:
            c=load(RAW/action/(opt+'-result.json'));baseline=json.loads(sealed('SCIENCE03_GROWN_INTERVAL_EVIDENCE.zip',key+opt+'-result.json'))
            assert all(x['returncode']==0 and x['seconds']<20 for x in c['runs'])
            assert all(c[k]==baseline[k] for k in ('checkpoint_sha256','direct_sha256','restored_sha256'))
            controls[action]={k:c[k] for k in ('checkpoint_sha256','direct_sha256','restored_sha256')}
        phase=load(RAW/'phase-retry'/(opt+'-result.json'));assert phase['status']=='REFINE_TRUE_PHASE_REFUSAL_ROLLBACK_SMALLER_RETRY_EXACT'
        previous=json.loads(sealed('SCIENCE03_LOWER_BOUND_INTEGRATED_EVIDENCE.zip','raw/phase/'+opt+'-result.json'))
        assert phase['retry_sha256']==previous['retry_sha256']
        for run in phase['runs']:
            assert run['returncode']==0 and run['seconds']<20
            for p in Path(run['argv'][-1]).glob('step*-before.bin'):assert p.read_bytes()==p.with_name(p.name.replace('-before','-after')).read_bytes()
        d=load(RAW/(opt+'-phase-temporal.json'));assert d['public_module_exact'];assert float(d['temporal'][0][2])>1e300 and float(d['temporal'][1][2])<1
        active=load(RAW/(opt+'-active-control.json'));baseline=json.loads(sealed('SCIENCE03_GROWN_INTERVAL_EVIDENCE.zip','raw/FMR/'+opt+'-fmr-result.json'))
        assert active['native']['returncode']==0 and active['native']['stdout']==baseline['native']['stdout'] and active['native']['seconds']<20
        refresh=load(RAW/(opt+'-refresh.json'));assert refresh['public_modules_exact'] and refresh['unchanged_other_objects']==191
        profiles[opt]=dict(endpoint=endpoint(r),files=files,inventory=rows,controls=controls,phase_retry_sha256=phase['retry_sha256'],actual_phase_temporal=d['temporal'],max_reported_work=max(int(l.split()[1]) for l in r['runs'][0]['stdout'].splitlines() if l.lstrip().startswith('FMR_SOURCE')),source_amount_uncertainty_oracle='SCIENCE03_BOUNDED_MEAN_SOURCE_QUALIFICATION.json',max_uniform_route_seconds=max(x['seconds'] for x in r['runs']))
    for key in ('endpoint','files','inventory','controls','phase_retry_sha256','actual_phase_temporal','max_reported_work'):
        assert profiles['O0'][key]==profiles['O2'][key],key
    result=dict(status='INTEGRATED_LOCATOR_UNIFORM19_PRIVATE_BYTES_OWN_RESTART_SOURCE_UNCERTAINTY_AND_TRUE_PHASE_ROLLBACK_RETRY_QUALIFIED_TIME_CONVERGENCE_OPEN',profiles=profiles,
       scope='Same original fixed two-cell family only. Existing positive source upper certificate first disproves necessary upper-negative bracket sign; no synthetic measured source. A final fresh actual negative adjacent-query receipt may be handed off only at exact last query day and paid-prefix equality, with unchanged once-only complete origin/point/context consumer. All cut/adjacent actual signs, source/native rows, inventories, phase and budget gates retained. Default remains off. Route C, original day66 UNKNOWN, full scientific/integration/application task open.',
       independent='All native physical material diagnostic lines and owner bytes equal the private qualified route, so its independent inventory and72SAT source/cell/pool/SPD equation checks apply to identical current data. Actual committed seven-grown event independently qualified by bounded real128source/Decimal100coefficients within stated native uncertainty; inherited subULP target retained FAIL. Not a formal IEEE/all-quadrature/globalODE certificate.',
       time='Uniform16nominal2^-19 proposals reach same1+2^-15endpoint, closure at1.0000069797671729still4.02996773864e-7days above independent continuum upper bound. No event/history convergence claim. Existing different full/half discrete phases still refuse with actual temporal huge; direct smaller retry actual temporal0.00583869353688and exact native equality. Unused max_temporal_indicator sentinel is not actual terr.',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status']);print('final',profiles['O0']['files']['write/final.bin'])
if __name__=='__main__':run()
