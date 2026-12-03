"""Private linear envelope: full128 success, recovery and disqualifying coarse regression."""
import json
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from audit_science03_clock_prefix_private import tree
from audit_science03_time_refine import inventory
ROOT=PREVIOUS.parent;RAW=ROOT/'arrival28-linear-private'
def load(p):return json.loads(Path(p).read_text())
def rows(t,label,stream='stdout'):return [l.split() for l in t[stream].splitlines() if l.lstrip().startswith(label+' ')]
def actual_inventory(runs):
    result=[]
    with localcontext() as c:
        c.prec=100;B=lambda x:D.from_float(float(x));area=B(.95)
        for t in runs:
            for row in rows(t,'MATERIAL_INTERVAL_DIAGNOSTIC','stderr'):
                v=list(map(B,row[3:]));dt=v[1]-v[0]
                defect=area*sum(v[8+i]-v[4+i] for i in range(2))+sum(v[12+i]-v[10+i] for i in range(2))-dt
                assert abs(defect)<D('2e-14'),defect
                result.append(dict(begin=str(v[0]),end=str(v[1]),actual_theta_macro_inventory=str(defect)))
    assert result;return result
def run():
    profiles={};contract=load(ROOT/'arrival28-slope-contract/audit.json')
    for opt in ('O0','O2'):
        b=load(RAW/(opt+'-dependency-build.json'));r=load(RAW/(opt+'-result.json'));t=r['trial']
        assert b['complete'] and len(b['objects'])==198 and b['public_module_bytes_exact'] and b['newly_compiled_bodies']==1
        for e in b['objects']:
            assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
            for p,h in e['modules'].items():assert sha(p)==h
        assert rows(t,'REFINE_ADMISSION')[0][4:7]==['T','T','T']
        assert sha(Path(r['folder'])/'result-owner.bin')=='14640993caf45e7e8e395426e7aeeba5c2c752ecde2286bc25146ab350ec046e'
        rec=load(ROOT/'arrival28-linear-recovery'/(opt+'-result.json'));trajectory=load(ROOT/'arrival28-linear-trajectory'/(opt+'-result.json'))
        rejects=rows(rec['runs']['retry-reject-retry'],'FMR_SOURCE')
        assert rejects[0][1:5]==['19958','0','arrival-vertical-budget','0']
        for mode in ('retry-direct','retry-cold'):
            assert rows(rec['runs'][mode],'REFINE_ADMISSION')[0][4:7]==['T','T','T']
            assert rows(rec['runs'][mode],'FMR_SOURCE')[0][1:4]==['18338','9','none']
        assert rec['retry_owner_sha256']=='739745b233734064b166429abe44ad2f235fdbe6b15f6fc6550615eb16f31030'
        assert rec['own18_sha256']=='14640993caf45e7e8e395426e7aeeba5c2c752ecde2286bc25146ab350ec046e'
        assert rec['own19_sha256']=='266beb50a2a693f5311c6eb81d1ea418e13319cff656c2ac440072dc26f5bae9'
        assert trajectory['final_sha256']=='5db318ebed41787b79a9b741bd0f982ad95d43e2c21265debffa33aca15b1ae2' and trajectory['refused_owner_sha256'] is None
        previous=load(ROOT/'clock-prefix-runtime-trajectory'/(opt+'-result.json'))
        folder=Path(trajectory['folder'])
        for i in range(1,28):assert (folder/'write'/f'step{i:03d}.bin').read_bytes()==(Path(previous['folder'])/'write'/f'step{i:03d}.bin').read_bytes()
        assert sha(folder/'write/step028.bin')==rec['own18_sha256'] and sha(folder/'write/step029.bin')==rec['own19_sha256']
        for mode,trial in trajectory['runs'].items():
            assert trial['returncode']==0 and len(rows(trial,'ARRIVAL_FMR_STATE'))==(128 if mode=='write' else 127)
            assert all(int(x[1])<=20000 for x in rows(trial,'FMR_SOURCE'))
        reference=load(ROOT/'arrival28-linear-reference'/f'{opt}-native001/partial-result.json')
        assert reference['runs']['own15']['returncode']==reference['runs']['fmr-original']['returncode']==0
        negative=reference['runs']['fmr-write'];assert negative['returncode']!=0
        assert rows(negative,'FMR_SOURCE')[0][1:5]==['20001','0','work-limit','0']
        closed={tuple(x[1:]) for x in rows(trajectory['runs']['write'],'ARRIVAL_FMR_CLOSED') if x[1]=='1'};assert len(closed)==1
        closure=next(iter(closed));elapsed=D.from_float(float(closure[3]))-1
        upper=D(load(REPO/'integration/macro-complete01/SCIENCE03_REFINEMENT64_ASSESSMENT.json')['continuum_padded_arrival_interval_days'][1])
        assert elapsed>upper
        runs=[t,*rec['runs'].values(),*trajectory['runs'].values(),*reference['runs'].values()]
        assert all(x['seconds']<20 and not x.get('timed_out') for x in runs)
        profiles[opt]=dict(probe_native=tree(r['folder']),recovery_native=tree(rec['folder']),trajectory_native=tree(trajectory['folder']),
            reference_negative_native=tree(reference['folder']),closure=list(closure),distance_above_continuum_upper=str(elapsed-upper),
            actual_inventory=actual_inventory([t,*rec['runs'].values(),*trajectory['runs'].values()]),
            stable_inventory=inventory([t,*rec['runs'].values(),*trajectory['runs'].values()]),
            known_regression='Existing accepted fmr-write coarse source route now refuses20001; this candidate is not admissible.')
    assert profiles['O0']==profiles['O2']
    result=dict(status='PRIVATE_LINEAR_ENVELOPE_FULL128_RECOVERY_NATIVE_PASS_BUT_EXISTING_COARSE_REFERENCE_REGRESSES_NOT_ADMISSIBLE',
        profiles=profiles,contract=contract['status'],production_changed=False,original_periods_launched=0,full_macro_goal_achieved=False,
        missing='Actual native envelope versus independent Decimal contract and negative helper tests remain unqualified. Existing coarse-reference regression disqualifies integration. Full general history/time/grid/application gates remain open.',
        next='Preserve this positive128 and negative coarse role. Derive a tighter paid grouped positive-root envelope before another implementation; do not special-case a time index, raise the cap or integrate the regressing global envelope.')
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
