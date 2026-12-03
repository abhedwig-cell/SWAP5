"""Native published suffix bounds and invalid/budget helper controls, O0/O2."""
import json
from decimal import Decimal as D
from pathlib import Path
from run_science03_cold_material import PREVIOUS
from audit_science03_arrival_group_contract import evaluate,B
ROOT=PREVIOUS.parent;RAW=ROOT/'arrival-group-unit'
def load(p):return json.loads(Path(p).read_text())
def rows(t,label):return [l.split()[1:] for l in t['stdout'].splitlines() if l.lstrip().startswith(label+' ')]
def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));assert r['public_module_bytes_exact'];profile=[]
        lines=(ROOT/'incremental-integrated20'/(opt+'-input.txt')).read_text().splitlines();q=[tuple(map(B,l.split())) for l in lines[2:2+int(lines[1])]]
        for case in r['cases'].values():
            raw=case['raw_context'];raw['roots']={int(k):[(D(a),D(b)) for a,b in v] for k,v in raw['roots'].items()};raw['values']={int(k):v for k,v in raw['values'].items()}
            valid=case['runs']['valid'];row=rows(valid,'GROUP_UNIT')[0];assert row[:4]==['0','T','T','1'] and row[5]=='T'
            actual_Cbase=rows(valid,'GROUP_UNIT_CBASE')[0][0];target=B(raw['config'][2]);assert abs(B(actual_Cbase)-target)<target*D('1e-14')
            raw['config'][2]=actual_Cbase;oracle=evaluate(raw,q);assert int(row[4])==oracle['proposed_priced_operations']
            upper={int(k):B(v) for k,v in rows(valid,'GROUP_UNIT_UPPER')};suffix=0;expected={}
            for frame in reversed(range(1,len(raw['frames'])+1)):
                c=next((x for x in oracle['cases'] if x['frame']==frame),None)
                if c:suffix=max(suffix,c['proposed_group_upper'])
                expected[frame]=B(suffix)
                assert abs(upper[frame]-expected[frame])<=max(D('1e-30'),expected[frame]*D('1e-12'))
                if c:assert upper[frame]>=D(c['native_slope'])
            controls={}
            for label,t in case['runs'].items():
                assert t['returncode']==0 and t['seconds']<20
                a=rows(t,'GROUP_UNIT')[0]
                if label.startswith('guard'):assert a[1:4]==['F','T','1'] and a[5]=='F' and not rows(t,'GROUP_UNIT_UPPER')
                if label.startswith('budget'):
                    limit=int(t['argv'][-1]);assert a[1:4]==['F','F','2'] and int(a[4])==limit+1 and a[5]=='F'
                    assert not rows(t,'GROUP_UNIT_UPPER')
                controls[label]=a
            profile.append(dict(native_upper={k:str(v) for k,v in upper.items()},native_Cbase=actual_Cbase,controls=controls))
        profiles[opt]=profile
    assert profiles['O0']==profiles['O2']
    original=load(RAW/'O0-002/partial-result.json');assert original['cases']['0']['runs']['guard9']['returncode']!=0
    r=dict(status='GROUP_NATIVE_SUFFIX_ENVELOPE_TEN_UNSUPPORTED_AND_THREE_BUDGET_CONTROLS_PASS_AFTER_FINITE_GUARD_FIX',profiles=profiles,
        negative='Original private helper O0 compound .or.amp<0 evaluated a quietNaN comparison and trapped; O2 returned unsupported. Original raw attempt retained. Explicit finite checks before comparisons now pass O0/O2.',
        scope='Three reconstructed literal raw helper inputs, coefficient normalization measured. Full198 public modules byteexact; private no-argument C test hook only, no production interface change or whole-owner binding claim.',
        production_changed=False,original_periods_launched=0,full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(r,indent=2)+'\n');print(r['status'])
if __name__=='__main__':run()
