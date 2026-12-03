"""Host publication/cold identity and independent per-physical-proposal ledgers."""
import json
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from audit_science03_time_refine import inventory
RAW=PREVIOUS.parent/'two-sided-fmr20'

def load(p):return json.loads(Path(p).read_text())
def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));diag=load(RAW/(opt+'-runtime-diagnostic.json'));folder=Path(r['folder'])
        assert len(r['build']['objects'])==198 and r['build']['complete']
        assert all(not e.get('reused_from_qualified_FMR_cache',False) for e in r['build']['objects'])
        assert diag['public_module_bytes_exact'] and diag['all_original_native_stdout_exact']
        assert r['direct_sha256']==r['cold_sha256']=='406385d9eb596cd128520f3867bcc35d70e64ff96bee721e59d9b297938efd2e'
        assert r['checkpoint_sha256']=='eabaa0397eceb060eb74644067920aafc5666dfb74cd828bc66806829bb31cfe'
        assert sha(folder/'original/refusal-owner.bin')==r['source_checkpoint_sha256']=='7cd473420b437d35a402bb39a531846f3f33566d095961634954e64ce886042d'
        for mode,rn in r['runs'].items():
            assert rn['returncode']==0 and rn['seconds']<20
            assert diag['runs'][mode]['stdout']==rn['stdout'] and diag['runs'][mode]['returncode']==0 and diag['runs'][mode]['seconds']<20
            for p in (folder/mode).glob('step*-before.bin'):assert p.read_bytes()==p.with_name(p.name.replace('-before','-after')).read_bytes()
        assert 'FMR_MACRO_FREE_CONTROL_PASS' in r['runs']['write']['stdout']
        records=inventory([r['runs']['write'],r['runs']['read']]);assert len(records)==9
        accounting={};temporal=[]
        for rn in diag['runs'].values():
            for line in rn['stderr'].splitlines():
                t=line.split()
                if t and t[0]=='TWO_SIDED_PHYSICAL_WORK_ERROR':accounting[(float(t[1]),float(t[2]))]=t
                if t and t[0]=='TWO_SIDED_ACTUAL_TEMPORAL':
                    assert 0<=float(t[3])<=float(t[4]);temporal.append(t)
        assert max(int(t[4]) for t in accounting.values())==15292
        assert [int(t[4]) for t in accounting.values() if t[3]=='1']==[15292,15072]
        events=[l.split() for l in r['runs']['write']['stdout'].splitlines() if l.lstrip().startswith('ARRIVAL_FMR_CLOSED') and l.split()[1]=='1']
        assert events and all(t[4]==events[0][4] for t in events)
        per_cell=[]
        with localcontext() as ctx:
            ctx.prec=100;B=lambda v:D.from_float(float(v));F=B(.95);C=B(.05);dc=8*B(1.5)/B(10)**2
            event=B(events[0][4])
            for rn in (r['runs']['write'],r['runs']['read']):
                for line in rn['stderr'].splitlines():
                    t=line.split()
                    if not t or t[0]!='MATERIAL_INTERVAL_DIAGNOSTIC':continue
                    flag=int(t[1]);v=list(map(B,t[3:]));t0,t1=v[:2];dt=t1-t0
                    mass=[F*(v[8+i]-v[4+i]) for i in range(2)];last_face=F*(v[7]-v[6]-1)
                    face=dt*last_face
                    if flag:
                        first=event-t0;last=t1-event;assert min(first,last)>0
                        wet=(v[10]+first-sum(mass))/C
                        lower_head=(F+dc*(D('.5')+wet))/(F+dc)
                        face=first*F*(lower_head-1)+last*last_face
                    q=accounting[(float(t0),float(t1))];assert int(q[4])<=20000
                    error=B(q[6]);average=B(q[7])
                    assert abs(dt*average-error)<=16*D(2)**-52*max(abs(error),D('1e-300'))
                    rows=[mass[0]-face-dt*v[14],mass[1]+face-dt*v[15]]
                    assert max(abs(x) for x in rows)+error<D('2e-15')
                    per_cell.append(dict(begin=str(t0),end=str(t1),event=bool(flag),rows_cm=list(map(str,rows)),
                        source_error_cm=str(error),physical_work=int(q[4]),interval_work=int(q[5])))
        profiles[opt]=dict(checkpoint_sha256=r['checkpoint_sha256'],direct_sha256=r['direct_sha256'],inventory=records,
            per_cell=per_cell,accounting=list(accounting.values()),temporal=temporal,closed_event=events[0][4],
            sentinel_note='REFINE_ADMISSION max_temporal_indicator is the existing unused huge sentinel; actual transaction terr is captured separately.')
    assert profiles['O0']==profiles['O2']
    result=dict(status='EXPLICIT_TWO_SIDED_FMR_S7_HOST_COMMIT_OWN_NATIVE_RESTART_AND_INDEPENDENT_LEDGERS_PASS',profiles=profiles,
        scope='Fresh complete198source ABI, same original controlled S7owner and original physical inputs, explicit owned arrival_source_policy2. One host S7->S8commit and S8->S9continuation, new-process own S8native read/continuation exact across O0/O2. Before/after uncommitted full-owner bytes unchanged; original0same20001refusal; actual no-macro hydrostatic control exact.',
        budgets='Read-only runtime-body/transaction-body diagnostic builds have exact public module bytes and every original stdout/native packet unchanged. All measured physical proposals <=20000; event proposals15292/15072 include existing prework4 plus interval15288/15068. Normal-source FMR_SOURCE542/578 is the LAST physical substep observation, not the event peak or summed logical trial. No physical budget pooling/reset; outer full/half are separate proposals under the original contract.',
        uncertainty='Event whole source allowance1.1519974e-19cm is exported as averaged rate error1.2079568e-13cm/day; half has corresponding error/dt. Fresh whole per-cell/CP gates include both left/remainder source allowances. IndependentDecimal100 inventories and per-cell face/source ledgers pass on all9valid full/half/continuation physical proposals.',
        temporal_scope='Actual local transaction error5.551115123125783e-17at event and0afterwards, within unchanged fixture tolerance1. This is not global temporal/source-history convergence: full/half share the same accepted S7prefix and both directly locate the event-containing affine prefix. Fixed-endpoint own16/32trajectories and independent continuum/history/grid qualification remain required.',
        diagnostic_compiler_negative='A separate O2private diagnostic of the large FMRbackend hit its existing60second compiler bound and launched no models. Normal O2fresh198build/model routes already passed. Equivalent small runtime-body diagnostics were compiled under the normal20second cap and measured exact O0/O2 data. No capraise, physics or model default change; failed compiler/source artifacts retained.',
        limitations='Controlled two-cell/domain1geometry and source family only, not originalday65/66, full macroprocess/options, spatial/dynamic/GWL/minstock qualification, canonical composition, complete481/cold application or independent hydrological application. Conditional arithmetic/library/source bounds, no global IEEE/ODE certificate. Global default remains original0; numerical2is explicit experimental configuration.',
        next='Qualify same fixed physical endpoint with default original16preservation and explicit candidate16/32own trajectories/native cold reader. Verify first7fine owners against original bytes, independent inventories and closure/history differences under unchanged caps, then choose the next necessary temporal/history or process gate.',
        automatic_canonical_admission=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'],len(profiles['O0']['per_cell']))

if __name__=='__main__':run()
