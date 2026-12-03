"""Coupled incremental preparation, including the fixed-budget preservation gate."""
import json
from decimal import Decimal as D
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from audit_science03_current_reference_integrated20 import files,successful
from audit_science03_time_refine import inventory,endpoint
ROOT=PREVIOUS.parent;RAW=ROOT/'incremental-integrated20'
def load(p):return json.loads(Path(p).read_text())
def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));old=load(ROOT/'prefix-fast20'/(opt+'-result.json'))
        assert r['steps']==32 and all(t['returncode']==1 and t['seconds']<20 for t in r['runs'])
        f=files(r['folder']);oldf=files(old['folder'])
        for mode in ('write','read'):
            for step in range(1 if mode=='write' else 2,7):
                for suffix in ('.bin','-before.bin','-after.bin'):
                    key=f'{mode}/step{step:03d}'+suffix;assert f[key]==oldf[key]
            assert f[mode+'/refusal-owner.bin']==f['write/step007.bin']
            for before in (Path(r['folder'])/mode).glob('*-before.bin'):
                assert before.read_bytes()==before.with_name(before.name.replace('-before','-after')).read_bytes()
        for step in range(2,8):assert f[f'write/step{step:03d}.bin']==f[f'read/step{step:03d}.bin']
        assert f['write/step007.bin']=='7cd473420b437d35a402bb39a531846f3f33566d095961634954e64ce886042d'
        rows=inventory(r['runs']);assert len(rows)==39
        work=[int(l.split()[1]) for l in r['runs'][0]['stdout'].splitlines() if l.lstrip().startswith('FMR_SOURCE')]
        assert work==[9239,9842,10931,11728,12607,13522,14968,20001]
        normal=load(ROOT/'incremental-integrated19'/(opt+'-result.json'));successful(normal['runs'])
        base=load(ROOT/'restored-locator19'/(opt+'-result.json'))
        assert files(normal['folder'])==files(base['folder'])
        assert inventory(normal['runs'])==inventory(base['runs']) and endpoint(normal)==endpoint(base)
        assert normal['final_sha256']=='20f0b7493650f8e966c3ad1b422c4465d0fa77f9040c738419df731f1734fd72'
        normalwork=[int(l.split()[1]) for l in normal['runs'][0]['stdout'].splitlines() if l.lstrip().startswith('FMR_SOURCE')]
        assert normalwork==[9815,10586,11441,19307,434,470,506,542,578,614,650,686,722,758,794,830]
        controls={}
        for kind in ('static-cold','grown-cold','phase-retry','active-control'):
            c=load(RAW/kind/(opt+'-result.json'));base=load(ROOT/'prefix-fast20'/kind/(opt+'-result.json'))
            successful(c.get('runs',[c.get('native')]))
            keys=[k for k in ('checkpoint_sha256','direct_sha256','restored_sha256','retry_sha256') if k in c]
            assert all(c[k]==base[k] for k in keys)
            if kind=='active-control':
                physical=lambda s:[l for l in s.splitlines() if l.lstrip().startswith(('FMR_MATERIAL_PASS','FMR_MATERIAL_STATE','FMR_NATIVE_COEFF','FMR_FRAME','SOURCE_CHECK','FMR_MACRO_FREE_CONTROL_PASS'))]
                assert physical(c['native']['stdout'])==physical(base['native']['stdout'])
            controls[kind]={k:c[k] for k in keys}
        retry=load(RAW/'eighth-retry'/(opt+'-result.json'));successful(retry['runs'])
        assert not retry['half_retry_accepted'] and retry['source_checkpoint_sha256']==retry['retry_sha256']==f['write/step007.bin']
        for trial in retry['runs']:
            sources=[l.split() for l in trial['stdout'].splitlines() if l.lstrip().startswith('FMR_SOURCE')]
            assert all(t[1:5]==['20001','0','grown-past-zero-crossing','0'] for t in sources)
            assert 'HALF_RETRY_REFUSAL_PASS' in trial['stdout']
            assert not any(l.lstrip().startswith('MATERIAL_INTERVAL_DIAGNOSTIC') for l in trial['stderr'].splitlines())
            for path in Path(trial['argv'][-1]).glob('*.bin'):assert sha(path)==retry['source_checkpoint_sha256']
        profiles[opt]=dict(files=f,work=work,inventory=rows,normal_final_sha256=normal['final_sha256'],normal_work=normalwork,
            controls=controls,retry_sha256=retry['retry_sha256'],half_retry_accepted=False)
    assert profiles['O0']==profiles['O2']
    result=dict(status='INCREMENTAL_ARRIVAL_PREPARATION_COUPLED_SEVEN_ACCEPTS_16ENDPOINT_PRESERVED_EIGHTH_AND_HALF_TRUE_REFUSALS',profiles=profiles,
        max_inventory_cm=str(max(abs(D(t['inventory_cm'])) for t in profiles['O0']['inventory'])),
        scope='Incremental same-context polynomial/birth completion replaces discarded repeated full preparation. Native16endpoint and all original packets/full/fine independentinventories exact; event19307 stays within20000. Uniform32 first6 complete owners unchanged, seventh14968work newly completes both fresh same-state/source/mass gates; ownreader/O0/O2exact. Actual eighthfull and one declared direct/afterrefusal half both20001workrefuse with no candidate, interval or hostcommit. Complete owner bytes remain originalS7; no accepted smaller retry claimed. Selected static/grown/phase/active/macrofree preserved. Experimental default-OFF runtime only.',
        limitations='Uniform32 endpoint still unqualified. Eighth failure is in grown-past-zero-crossing during arrival composition, not the previous internal Newton recheck. This stage label alone does not identify iteration stagnation, physical root absence or a correctable source/Jacobian defect. No temporal/event/history convergence, fresh independent per-cell source oracle for S7, grid/fullprocess/generalapplication/IEEEcertificate or canonical admission claim.',
        next='Measure actual source/refinement/cut/birth-frame contributions for the original eighth arrival attempt and its already declared half, retaining exact stdout/native/status/work. Read original pointwise max-law and current chronological source integration before selecting another change. No further retry search, capraise/reset, cached state-dependent flux, relaxed guards or broadcampaign. Fullscientific/canonical/day65/66/full481/cold/independentapplicationgates open.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],result['max_inventory_cm'])
if __name__=='__main__':run()
