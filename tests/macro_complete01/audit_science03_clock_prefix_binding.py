"""Audit literal binary128 words, paid cache guards and exhaustion controls."""
import json
from pathlib import Path
from run_science03_clock_prefix_binding import RAW,load

def rows(t,label):
    return [l.split()[1:] for l in (t['stdout']+'\n'+t['stderr']).splitlines() if l.split() and l.split()[0]==label]
def one(t,label):
    r=rows(t,label);assert len(r)==1,(label,r);return r[0]
def run():
    profiles={};semantic=[]
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));pairs=[]
        for key,c in r['cases'].items():
            a,b=c['0'],c['1']
            assert one(a,'CLOCK_PREFIX_WORDS')==one(b,'CLOCK_PREFIX_WORDS')==one(b,'CLOCK_PREP_WORDS')
            assert one(a,'CLOCK_GLOBAL_WORDS')==one(b,'CLOCK_GLOBAL_WORDS')
            assert one(a,'STATIC_SEED_SOURCE_VALUES')==one(b,'STATIC_SEED_SOURCE_VALUES')
            assert one(b,'CLOCK_PREP')==['T','1','606']
            assert one(b,'CLOCK_BIND')[:3]==['T','1','55'] and len(rows(b,'CLOCK_HIT'))==1
            assert int(one(a,'STATIC_SEED_SOURCE_UNIT')[2])-int(one(b,'STATIC_SEED_SOURCE_UNIT')[2])==496
            assert int(one(b,'CLOCK_CASE')[3])-int(one(a,'CLOCK_CASE')[3])==110
            pairs.append(dict(capture=key,prefix_words=one(a,'CLOCK_PREFIX_WORDS'),global_words=one(a,'CLOCK_GLOBAL_WORDS'),values=one(a,'STATIC_SEED_SOURCE_VALUES')))
        assert len(pairs)==18
        c=next(c for c in r['cases'].values() if '15' in c);base=c['0'];guards={}
        for k,t in c.items():
            assert t['returncode']==0 and t['seconds']<20
            prep=one(t,'CLOCK_PREP');case=one(t,'CLOCK_CASE');source=one(t,'STATIC_SEED_SOURCE_UNIT')
            assert int(case[3])==int(prep[2])+int(source[2])
            n=int(k)
            if n in (2,3,4,5,6,7,13):
                assert prep==['T','1','606'] and one(t,'CLOCK_BIND')[:2]==['F','3']
                assert not rows(t,'CLOCK_HIT') and one(t,'STATIC_SEED_SOURCE_VALUES')==one(base,'STATIC_SEED_SOURCE_VALUES')
                assert int(source[2])==int(one(base,'STATIC_SEED_SOURCE_UNIT')[2])+int(one(t,'CLOCK_BIND')[2])
            if n in (10,11,12):
                assert prep[:2]==['F','3'] and not rows(t,'CLOCK_HIT') and not rows(t,'CLOCK_BIND')
                assert one(t,'STATIC_SEED_SOURCE_VALUES')==one(base,'STATIC_SEED_SOURCE_VALUES')
            if n in (8,9):
                assert prep==['F','2',str(n-7)] and case[1]=='F' and source[:3]==['F','2','0']
                assert not rows(t,'CLOCK_PREFIX_WORDS') and not rows(t,'CLOCK_HIT')
            if n in (14,15):
                assert source[:2]==['F','2'] and int(source[2])==int(case[2])+1
                assert one(t,'CLOCK_BIND')[:2]==(['F','2'] if n==14 else ['T','1'])
                assert not rows(t,'CLOCK_HIT') and not rows(t,'CLOCK_PREFIX_WORDS')
            guards[k]=dict(preparation=prep,case=case,source=source,bind=rows(t,'CLOCK_BIND'))
        for c1 in r['cases'].values():
            for t in c1.values():assert t['seconds']<20 and t['returncode']==0
        profiles[opt]=dict(pairs=pairs,guards=guards)
        policy=load(RAW.parent/'clock-prefix-policy1'/(opt+'-result.json'))
        assert policy['all_incumbent_policy1_native_exact'] and policy['native_files']==95
        assert policy['final_sha256']=='20f0b7493650f8e966c3ad1b422c4465d0fa77f9040c738419df731f1734fd72'
        assert all(t['seconds']<20 and t['returncode']==0 for t in policy['runs'].values())
        profiles[opt]['policy1']=dict(native_files=95,final_sha256=policy['final_sha256'],write_and_cold_read_exact=True)
        semantic.append((pairs,guards))
    assert semantic[0]==semantic[1],'O0/O2 semantic or binary words differ'
    result=dict(status='18_LITERAL_BINARY128_PAIRS_AND14_PAID_CACHE_GUARDS_PASS',profiles=profiles,
        scope='Literal two-cell original26 candidates only; not a global IEEE/libm or field qualification.',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':run()
