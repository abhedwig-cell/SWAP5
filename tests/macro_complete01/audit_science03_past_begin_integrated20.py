"""Audit the paid past-reference memo against unchanged physical/native controls."""
import json,zlib
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from run_science03_arrival_cold import sealed
from audit_science03_time_refine import inventory,endpoint
ROOT=PREVIOUS.parent;RAW=ROOT/'past-begin-integrated20'
def load(p):return json.loads(Path(p).read_text())
def files(folder):
    result={}
    for p in Path(folder).rglob('*.bin'):
        data=p.read_bytes();assert zlib.crc32(data[:-4])==int.from_bytes(data[-4:],'little'),str(p)
        result[p.relative_to(folder).as_posix()]=sha(p)
    return result
def successful(runs):
    assert all(r['returncode']==0 and r['seconds']<20 for r in runs)
def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));old=load(ROOT/'time-refine20'/(opt+'-result.json'))
        assert r['steps']==32 and all(x['returncode']!=0 and x['seconds']<20 for x in r['runs'])
        f=files(Path(r['folder']));oldf=files(Path(old['folder']))
        for mode in ('write','read'):
            for step in range(1 if mode=='write' else 2,5):
                for suffix in ('.bin','-before.bin','-after.bin'):
                    key=f'{mode}/step{step:03d}'+suffix
                    assert f[key]==oldf[key],key
            for p in (Path(r['folder'])/mode).glob('step*-before.bin'):
                assert p.read_bytes()==p.with_name(p.name.replace('-before','-after')).read_bytes()
            assert f[mode+'/refusal-owner.bin']==f['write/step005.bin']
        for step in range(2,6):assert f[f'write/step{step:03d}.bin']==f[f'read/step{step:03d}.bin']
        work=[int(l.split()[1]) for l in r['runs'][0]['stdout'].splitlines() if l.lstrip().startswith('FMR_SOURCE')]
        assert work==[9215,10369,14334,16664,18905,20001]
        rows=inventory(r['runs']);assert len(rows)==27
        normal=load(ROOT/'past-begin-integrated19'/(opt+'-result.json'));successful(normal['runs'])
        normalf=files(Path(normal['folder']));normalold=load(ROOT/'locator-integrated19/audit.json')['profiles'][opt]
        assert {k:v for k,v in normalf.items() if k!='checkpoint.bin'}==normalold['files']
        assert normalf['checkpoint.bin']==normalf['write/step001.bin']
        assert inventory(normal['runs'])==normalold['inventory']
        assert endpoint(normal)==normalold['endpoint']
        assert normal['final_sha256']=='20f0b7493650f8e966c3ad1b422c4465d0fa77f9040c738419df731f1734fd72'
        controls={}
        for action,key in [('static-cold','raw/grown-interval/legacy-FMR/'),('grown-cold','raw/grown-cold/')]:
            c=load(RAW/action/(opt+'-result.json'));successful(c['runs'])
            base=json.loads(sealed('SCIENCE03_GROWN_INTERVAL_EVIDENCE.zip',key+opt+'-result.json'))
            controls[action]={k:c[k] for k in ('checkpoint_sha256','direct_sha256','restored_sha256')}
            assert all(c[k]==base[k] for k in controls[action])
        phase=load(RAW/'phase-retry'/(opt+'-result.json'));successful(phase['runs'])
        assert phase['status']=='REFINE_TRUE_PHASE_REFUSAL_ROLLBACK_SMALLER_RETRY_EXACT'
        phaseold=json.loads(sealed('SCIENCE03_LOWER_BOUND_INTEGRATED_EVIDENCE.zip','raw/phase/'+opt+'-result.json'))
        assert phase['retry_sha256']==phaseold['retry_sha256']
        active=load(RAW/'active-control'/(opt+'-result.json'));successful([active['native']])
        baseline=json.loads(sealed('SCIENCE03_GROWN_INTERVAL_EVIDENCE.zip','raw/FMR/'+opt+'-fmr-result.json'))
        physical=lambda s:[l for l in s.splitlines() if l.lstrip().startswith(('FMR_MATERIAL_PASS','FMR_MATERIAL_STATE','FMR_NATIVE_COEFF','FMR_FRAME','SOURCE_CHECK','FMR_MACRO_FREE_CONTROL_PASS'))]
        assert physical(active['native']['stdout'])==physical(baseline['native']['stdout'])
        point=load(ROOT/'past-begin-points20'/(opt+'-result.json'));successful([point['native']])
        assert point['source_checkpoint_sha256']==f['write/step004.bin']
        plines=[l.split() for l in point['native']['stdout'].splitlines()]
        pwork=[list(map(int,t[1:])) for t in plines if t[0]=='PAST_POINT_WORK']
        assert pwork==[[1,1110,1132,820,3706],[2,990,1012,700,7006],[3,1092,1116,720,10604]]
        pfields=[t[2:] for t in plines if t[0]=='PAST_POINT_PHYSICS'];assert len(pfields)==3 and all(len(t)==13 for t in pfields)
        actual=[]
        for l in r['runs'][0]['stderr'].splitlines():
            t=l.split()
            if t and t[0]=='MATERIAL_INTERVAL_DIAGNOSTIC' and float(t[3])>=1+4*2**-20:actual.append(t)
        assert len(actual)==3
        # Native J follows14 state/time fields after the diagnostic tag/two flags.
        for t,fields in zip(actual,pfields):assert float(t[17])==float(fields[1]),(t,fields)
        profiles[opt]=dict(files=f,work=work,inventory=rows,normal_final_sha256=normal['final_sha256'],controls=controls,
            phase_retry_sha256=phase['retry_sha256'],active_physical=physical(active['native']['stdout']),
            active_work_lines=[l for l in active['native']['stdout'].splitlines() if l.lstrip().startswith(('FMR_SOURCE','FMR_REFUSAL'))],
            point_physical=pfields,point_work=pwork,point_aggregate_work=10604,
            model_seconds=[x['seconds'] for x in r['runs']+normal['runs']+phase['runs']]+[active['native']['seconds'],point['native']['seconds']])
    for k in profiles['O0']:
        if k!='model_seconds':assert profiles['O0'][k]==profiles['O2'][k],k
    result=dict(status='PAID_PAST_BEGIN_MEMO_COUPLED_EQUIVALENCE_AND_NATIVE_REGRESSIONS_QUALIFIED_FIVE_ACCEPTS_SIXTH_WORK_REFUSED',profiles=profiles,
        scope='Default-off fixed two-cell family. Original GP path absent optional memo, cold and warm cache match13physical fields exactly at actual new fifth-full/fine1/fine2 logged native endpoints. Fine2 context is reconstructed with original native builder from the actual fine1 endpoint; not an independently serialized half-step. No current flux/head/water cache. Misses still evaluate original candidate source, all guards/work paid. Independent Decimal100 past-reference proof in prior contract; these are equivalence checks, not a new independent full-flux oracle.',
        limitations='No32-step endpoint/contact event/history convergence; no original day66 root proof, field bridge or full migration. First short-history attempt costs68more work than uncached route; later savings are reported without changing caps. Active and macro-free physical fields exact; legitimate work counter changes are retained separately. Whole Route C remains.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status']);print('new owner',profiles['O0']['files']['write/step005.bin'])
if __name__=='__main__':run()
