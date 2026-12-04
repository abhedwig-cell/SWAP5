"""One paid current profile plus selected birth observation, no flux claim."""
import json
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,sha
from run_science03_cold_material import PREVIOUS
from qualify_science03_pooled_enclosure import actual
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-factored-pair'
def load(p):return json.loads(Path(p).read_text())
def rows(text,key):return [l.split() for l in text.splitlines() if l.startswith(key+' ')]
def run():
    mp.mp.dps=65;variants={o:load(RAW/f'{o}-result.json') for o in ('O0','O2')}
    prior=json.loads(actual('SCIENCE03_POOLED_NATIVE_FACTORED_EVIDENCE.zip','qualification.json'))
    old_column=json.loads(actual('SCIENCE03_POOLED_NATIVE_ENCLOSURE_EVIDENCE.zip','raw/pooled-enclosure-column/audit.json'))
    truths=[mp.mpf(prior['oracles']['end']['value']),mp.mpf(old_column['node2_oracles']['4']['value']),mp.mpf(prior['oracles']['birth']['value'])]
    observations=[]
    for opt,r in variants.items():
        assert sha(r['source'])==r['source_sha256']==sha(REPO/'tests/macro_complete01/science03_pooled_factored_pair_probe.f90')
        assert sha(r['object'])==r['object_sha256'] and sha(r['executable'])==r['executable_sha256']
        for key in ('trial','cold','late_refusal','retry'):assert r[key]['returncode']==0 and r[key]['seconds']<20
        assert r['trial']['stdout']==r['cold']['stdout']==r['retry']['stdout']
        current=rows(r['trial']['stdout'],'PAIR_CURRENT');birth=rows(r['trial']['stdout'],'PAIR_BIRTH')
        assert len(current)==2 and len(birth)==1
        for i,t in enumerate([*current,*birth]):
            start=2 if i<2 else 1;value=mp.mpf(float(t[start]));error=mp.mpf(float(t[start+1]))
            assert abs(value-truths[i])<=error<=mp.mpf(float(2e-15))
            observations.append(dict(opt=opt,quantity=('current-node1','current-node2','selected-birth-node1')[i],
                value=str(value),allowance=str(error),error=str(abs(value-truths[i]))))
        result=rows(r['trial']['stdout'],'PAIR_RESULT')[0]
        assert result[1:5]==['20000','18935','3','1'] and result[-1]=='T'
        refused=rows(r['late_refusal']['stdout'],'PAIR_RESULT')[0]
        assert refused[1:5]==['18934','18935','3','2'] and refused[-1]=='F' and mp.mpf(refused[5])==mp.mpf(refused[6])==0
        assert len(rows(r['late_refusal']['stdout'],'PAIR_CURRENT'))==2 and not rows(r['late_refusal']['stdout'],'PAIR_BIRTH')
        for file in ('own-component.bin','cold/own-component.bin','late-refusal/own-component.bin','late-refusal/retry/own-component.bin'):
            assert (Path(r['folder'])/file).read_bytes()==Path(r['input']).read_bytes()
    assert all(variants['O0'][key]['stdout']==variants['O2'][key]['stdout'] for key in ('trial','cold','late_refusal','retry'))
    result=dict(status='SELECTED_FULL_CURRENT_PROFILE_AND_ONE_BIRTH_REFERENCE_SINGLE_NATIVE_CAP_PASS_O0_O2',variants=variants,
        observations=observations,whole_selected_reference_work=18935,remaining_source_headroom=1065,
        completed_current_profile_work=8787,late_limit=18934,late_refusal_work=18935,
        scope='Actual two-cell common-reference vector at end4 and one upper-cell reference at the supplied nearest-real128 material birth, same original immutable candidate and one shared counter. Sum printed by PAIR_RESULT is a dimensionless diagnostic only, never a water balance or a shared physical clock.',
        birth_query_scope='Native reference is bounded at the supplied real128 query. The physical birth-time uncertainty and its effect on Tbirth/point flux remain to be bound; no physical point-source receipt exists yet.',
        whole_pointwise_flux_qualified=False,whole_coupled_source_qualified=False,current198_runtime_integration=False,
        native_state_layout_changed=False,production_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'selected-input.bin').write_bytes(Path(variants['O0']['input']).read_bytes())
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
