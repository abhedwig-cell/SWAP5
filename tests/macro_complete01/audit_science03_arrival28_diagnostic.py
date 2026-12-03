"""Identify original28 paid preparation and true inner exhaustion, without a fix."""
import json
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'arrival28-diagnostic'
def load(p):return json.loads(Path(p).read_text())
def rows(t,label):return [l.split()[1:] for l in t['stderr'].splitlines() if l.lstrip().startswith(label+' ')]
def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));t=r['trial'];folder=Path(r['folder'])
        original=load(ROOT/'clock-prefix-runtime-trajectory'/(opt+'-result.json'))
        owner=Path(original['folder'])/'write/step027.bin'
        assert t['returncode']==0 and t['seconds']<20 and r['public_module_bytes_exact']
        for name in ('step028-before.bin','step028-after.bin','result-owner.bin'):assert (folder/name).read_bytes()==owner.read_bytes()
        for e in r['replacements']:assert e['compile']['returncode']==0 and e['compile']['seconds']<20
        prep=rows(t,'ARRIVAL28_LOCATION_PREPARE');complete=rows(t,'ARRIVAL28_LOCATION_COMPLETE')
        birth=rows(t,'ARRIVAL28_PLAN_BIRTH');slope=rows(t,'ARRIVAL28_PLAN_SLOPE')
        assert len(prep)==len(complete)==len(birth)==len(slope)==1
        assert prep[0][1:]==['3483','19998','2818','T','1']
        assert complete[0][1:]==['16690','19998','12533','T','1']
        assert birth[0]==['543','T','1','15841'] and slope[0]==['12533','T','1','15841']
        assert int(slope[0][0])-int(birth[0][0])==11990
        src=rows(t,'ARRIVAL28_LOCATION_SOURCE');assert len(src)==3
        assert src[0][1:]==['665','19998','653','F','3','static-prefix-contract']
        assert src[1][1:]==['18434','19998','1744','T','1','none']
        assert src[2][1:]==['19999','19998','456','F','3','grown-prefix-contract']
        cache=rows(t,'ARRIVAL28_CACHE');assert len(cache)==2
        assert cache[0][:3]==['T','1','112'] and cache[0][-1]=='1'
        assert cache[1][:3]==['F','345','456'] and cache[1][-1]=='2'
        prefix=rows(t,'ARRIVAL28_PREFIX');assert [p[4] for p in prefix]==['3308','455']
        for v in rows(t,'ARRIVAL28_INPUT'):
            theta,sat,new,old,height,stock,expected=map(float,v)
            assert theta<sat and old<=new<=height and abs(stock-expected)<=2e-14
        assert all(v[0]=='T' and float(v[1])>0 for v in rows(t,'ARRIVAL28_CLOCK'))
        assert not rows(t,'REFINE21_CONFIGURED') and not rows(t,'REFINE128_PROVIDER')
        assert 'grown-prefix-contract' in t['stdout'] and '20001' in t['stdout']
        profiles[opt]=dict(preparation=prep,completion=complete,birth=birth,slope=slope,source=src,cache=cache,
            prefix=prefix,inputs=rows(t,'ARRIVAL28_INPUT'),clock=rows(t,'ARRIVAL28_CLOCK'),owner_sha256=sha(owner))
    assert profiles['O0']==profiles['O2']
    result=dict(status='ORIGINAL28_PRE_RICHARDS_BIRTH_SLOPE11990_AND_INNER_CACHE_BUDGET_EXHAUSTION_IDENTIFIED',
        profiles=profiles,production_changed=False,original_periods_launched=0,full_macro_goal_achieved=False,
        conclusion='Inner material-age cache status2 is not propagated by the arrival source, which returns default3 under grown-prefix-contract. This does not establish a physical contract error, absent root or accepted retry.',
        next='Bound the cost and validity of birth-slope preparation and inner prefix evaluation within the same physical budget; preserve all final same-state queries and exact rollback. No cap increase.')
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
