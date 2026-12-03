"""Fixed private group proof, live bounds/ledgers, full128 and original reference gate."""
import json
from decimal import Decimal as D
from pathlib import Path
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from audit_science03_clock_prefix_private import tree
from audit_science03_arrival28_linear_private import actual_inventory
from audit_science03_time_refine import inventory
from audit_science03_arrival_group_contract import contexts,evaluate,B
ROOT=PREVIOUS.parent;RAW=ROOT/'arrival-group-fixed'
def load(p):return json.loads(Path(p).read_text())
def rows(t,label,stream='stdout'):return [l.split() for l in t[stream].splitlines() if l.lstrip().startswith(label+' ')]
def run():
    contract=load(ROOT/'arrival-group-contract/audit.json');unit=load(ROOT/'arrival-group-unit/audit.json');profiles={}
    for opt in ('O0','O2'):
        build=load(RAW/(opt+'-dependency-build.json'));assert build['complete'] and build['public_module_bytes_exact'] and build['newly_compiled_bodies']==1
        assert len(build['objects'])==build['inherited_fresh_source_closure']==198
        for e in build['objects']:
            assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
            for p,h in e['modules'].items():assert sha(p)==h
        probe=load(ROOT/'arrival-group-fixed-probe'/(opt+'-result.json'));recovery=load(ROOT/'arrival-group-fixed-recovery'/(opt+'-result.json'))
        ref=load(ROOT/'arrival-group-fixed-reference'/(opt+'-result.json'));oldref=load(ROOT/'clock-prefix-runtime-reference'/(opt+'-result.json'))
        trajectory=load(ROOT/'arrival-group-fixed-trajectory'/(opt+'-result.json'));oldtrajectory=load(ROOT/'arrival28-linear-trajectory'/(opt+'-result.json'))
        policy1=load(ROOT/'arrival-group-fixed-policy1'/(opt+'-result.json'));live=load(ROOT/'arrival-group-live'/(opt+'-result.json'))
        assert tree(ref['folder'])==tree(oldref['folder'])
        assert tree(trajectory['folder'])==tree(oldtrajectory['folder'])
        assert tree(probe['folder'])==tree(live['folder']) and live['all_prior_stdout_and_native_bytes_exact']
        assert probe['result_owner_sha256']==recovery['own18_sha256']=='14640993caf45e7e8e395426e7aeeba5c2c752ecde2286bc25146ab350ec046e'
        assert recovery['retry_owner_sha256']=='739745b233734064b166429abe44ad2f235fdbe6b15f6fc6550615eb16f31030'
        assert recovery['own19_sha256']=='266beb50a2a693f5311c6eb81d1ea418e13319cff656c2ac440072dc26f5bae9'
        assert rows(recovery['runs']['retry-reject-retry'],'FMR_SOURCE')[0][1:5]==['18466','0','arrival-vertical-budget','0']
        for label in ('retry-direct','retry-cold'):
            assert rows(recovery['runs'][label],'REFINE_ADMISSION')[0][4:7]==['T','T','T']
            assert rows(recovery['runs'][label],'FMR_SOURCE')[0][1:4]==['18338','9','none']
        assert trajectory['final_sha256']=='5db318ebed41787b79a9b741bd0f982ad95d43e2c21265debffa33aca15b1ae2' and trajectory['refused_owner_sha256'] is None
        for mode,t in trajectory['runs'].items():assert len(rows(t,'ARRIVAL_FMR_STATE'))==(128 if mode=='write' else 127)
        assert policy1['all_incumbent_policy1_native_exact'] and policy1['native_files']==95
        physical=rows(live['trial'],'REFINE128_PHYSICAL','stderr');assert [int(x[3]) for x in physical]==[17820,17774,18466]
        for x in physical:assert int(x[3])<=20000 and float(x[4])*float(x[2])<2e-15 and abs(float(x[5]))<2e-15 and abs(float(x[6]))<2e-14
        temporal=rows(live['trial'],'REFINE128_TEMPORAL','stderr');assert len(temporal)==1 and float(temporal[0][3])<=float(temporal[0][4])==1
        begins=rows(live['trial'],'GROUP_LIVE_BEGIN','stderr');ends=rows(live['trial'],'GROUP_LIVE_END','stderr')
        assert [int(e[1])-int(b[1]) for b,e in zip(begins,ends)]==[1380,1410] and all(e[-1]=='T' for e in ends)
        lines=(ROOT/'incremental-integrated20'/(opt+'-input.txt')).read_text().splitlines();q=[tuple(map(B,l.split())) for l in lines[2:2+int(lines[1])]]
        cases=contexts(live['trial']);oracle=[evaluate(c,q) for c in cases];assert len(cases)==2
        observed=[]
        for l in live['trial']['stderr'].splitlines():
            t=l.split()
            if not t:continue
            if t[0]=='GROUP_LIVE_BEGIN':observed.append(dict(raw={},suffix={}))
            elif t[0]=='GROUP_LIVE_RAW':observed[-1]['raw'][int(t[1])]=B(t[2])
            elif t[0]=='GROUP_LIVE_SUFFIX':observed[-1]['suffix'][int(t[1])]=B(t[2])
        for c,o,obs,b,e in zip(cases,oracle,observed,begins,ends):
            assert o['proposed_priced_operations']==int(e[1])-int(b[1])
            target={x['frame']:x for x in o['cases']};suffix=D(0)
            for k in range(len(c['frames']),0,-1):
                if k in target:
                    x=target[k];v=obs['raw'][k];assert v>=D(x['native_slope'])
                    assert abs(v-B(x['proposed_group_upper']))<v*D('1e-12');suffix=max(suffix,v)
                assert obs['suffix'][k]==suffix
        runs=[probe['trial'],live['trial'],*recovery['runs'].values(),*ref['runs'].values(),*trajectory['runs'].values(),*policy1['runs'].values()]
        assert all(t['seconds']<20 and t['returncode']==0 and not t.get('timed_out') for t in runs)
        profiles[opt]=dict(native_probe=tree(probe['folder']),native_recovery=tree(recovery['folder']),native_reference=tree(ref['folder']),native_trajectory=tree(trajectory['folder']),
            native_policy1=tree(policy1['folder']),physical=physical,temporal=temporal,helper_work=[1380,1410],
            live_published_bounds=[{k:{i:str(v) for i,v in x.items()} for k,x in obs.items()} for obs in observed],
            actual_inventory=actual_inventory([probe['trial'],*recovery['runs'].values(),*trajectory['runs'].values()]),
            stable_inventory=inventory([probe['trial'],*recovery['runs'].values(),*trajectory['runs'].values()]))
    assert profiles['O0']==profiles['O2']
    result=dict(status='PRIVATE_FIXED_GROUP_NATIVE_BOUNDS_NEGATIVES_LEDGERS_RECOVERY_FULL128_AND_ALL_ORIGINAL_REFERENCES_PASS',profiles=profiles,
        independent_contract=contract['status'],native_unit=unit['status'],production_changed=False,original_periods_launched=0,full_macro_goal_achieved=False,
        scope='Conditional fixed-rule positive-root derivative proof and explicit-policy2 numerical preparation. Full128 fixture success does not prove general IEEE/libm, time/history/grid accuracy or original day66/canonical/full application admission.',
        next='Integrate only the fixed qualified one-body group helper, with current198 public-module identity and exact private/native/reference/recovery/128 replay. Preserve earlier linear regression and original NaN trap roles. Then assess original128 closure/history convergence before extending to general process/application gates.')
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
