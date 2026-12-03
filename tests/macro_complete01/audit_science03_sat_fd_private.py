"""Private SAT FD identity, negative guards, actual work, independent ledgers and rollback."""
import json,zlib
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from audit_science03_time_refine import inventory
ROOT=PREVIOUS.parent;RAW=ROOT/'sat-fd-private'

def load(p):return json.loads(Path(p).read_text())
def lines(r,prefix,stream='stderr'):
    return [l.split() for l in r[stream].splitlines() if l.lstrip().startswith(prefix)]

def run():
    profiles={}
    for opt in ('O0','O2'):
        p=load(RAW/(opt+'-result.json'));r=load(ROOT/'sat-fd-retry'/(opt+'-result.json'));d=load(ROOT/'sat-fd-diagnostic'/(opt+'-result.json'))
        assert p['public_module_bytes_exact'] and d['public_module_bytes_exact'] and d['all_prior_stdout_and_native_bytes_exact']
        for records in (p['runs'],r['runs'],d['runs']):assert all(x['returncode']==0 and x['seconds']<20 for x in records.values())
        a=lines(p['runs']['audit'],'SAT_FD_ORIGINAL_AUDIT');assert len(a)==4 and all(v[1:]==['T']*4 for v in a)
        negative={}
        for name,run in p['runs'].items():
            if not name.startswith('negative-'):continue
            controls=lines(run,'SAT_FD_NEGATIVE_GUARD');assert controls and all(v[2]=='F' and int(v[3])>0 for v in controls)
            assert not lines(run,'SAT_FD_REUSE ')
            assert 'work-limit' in run['stdout'];negative[name]=controls
        assert len(negative)==10
        cells=[];accounting=[]
        with localcontext() as ctx:
            ctx.prec=100;B=lambda v:D.from_float(float(v));F=B(.95)
            for mode in ('candidate','original-direct'):
                run=d['runs'][mode];work={(float(v[1]),float(v[2])):v for v in lines(run,'SAT_FD_RUNTIME_WORK')}
                for v in lines(run,'MATERIAL_INTERVAL_DIAGNOSTIC'):
                    assert v[1:3]==['0','1'];data=list(map(B,v[3:]));begin,end=data[:2];dt=end-begin
                    counter=work[(float(begin),float(dt))];assert counter[6]=='T'
                    whole_error=dt*B(counter[7]);cost=sum(map(int,counter[3:6]))+2;assert cost<=20000
                    mass=[F*(data[8+i]-data[4+i]) for i in range(2)]
                    face=dt*F*(data[7]-data[6]-1)
                    residuals=[mass[0]-face-dt*data[14],mass[1]+face-dt*data[15]]
                    assert max(abs(x) for x in residuals)+whole_error<D('2e-15')
                    cells.append(dict(mode=mode,begin=str(begin),end=str(end),row_cm=list(map(str,residuals)),source_error_cm=str(whole_error),physical_work=cost))
                    accounting.append(cost)
            assert accounting==[17022,13694,14201,15983]
        assert len(inventory([d['runs']['candidate']]))==3
        rr=r['runs']['reject-retry'];direct=r['runs']['direct'];cold=r['runs']['cold']
        assert len(lines(rr,'SAT_FD_REUSE '))>=4
        reports=lines(rr,'FMR_SOURCE','stdout');assert reports[0][1:4]==['17020','10','work-limit']
        assert all('growing-young-derivative-bound' in x['stdout'] for x in (rr,direct,cold))
        # Compare actual retry tail, not the preceding intentionally rejected large attempt.
        tail=rr['stdout'].split(' REFINE_ADMISSION ')[-1]
        assert tail==direct['stdout'].split(' REFINE_ADMISSION ')[-1]==cold['stdout'].split(' REFINE_ADMISSION ')[-1]
        assert r['final_sha256']==r['initial_sha256']=='83bb173644338d67c49c52e4ec32ef6915dac136c1734dc51e2ab910d55d3bdb'
        assert 'SAT_FD_REUSE ' not in d['runs']['original-direct']['stderr']
        native={}
        for label,record in (('point',p),('retry',r),('diagnostic',d)):
            folder=Path(record['folder'])
            for path in folder.rglob('*.bin'):
                data=path.read_bytes();assert zlib.crc32(data[:-4])==int.from_bytes(data[-4:],'little')
                native[label+'/'+path.relative_to(folder).as_posix()]=sha(path)
        final=sha(Path(p['folder'])/'candidate/result-owner.bin')
        profiles[opt]=dict(candidate_sha256=final,negative_controls=negative,independent_cells=cells,
            inventory=inventory([d['runs']['candidate']]),work=accounting,native=native,
            exact_original_FD_audits=a,private_provider_counts=lines(p['runs']['candidate'],'SAT_FD_PROPOSAL'),
            rollback_owner_sha256=r['initial_sha256'],smaller_retry_refusal=reports[-1][1:4])
    assert profiles['O0']==profiles['O2']
    result=dict(status='PRIVATE_SAT_FD_EXACT_AUDIT_TEN_NEGATIVE_GUARDS_HOST_STEP_AND_ROLLBACK_PASS_SMALLER_RETRY_REFUSES',profiles=profiles,
        scope='Private-body candidate only, original exact controlled64trajectory step011native owner and same physical source law. Four lower SAT FD columns audited against complete original reconstruction with all extra work charged; every flux/error and entire candidate exact. Numerical tangent subtraction/division remains unchanged. Ten mutated dependency guards refuse reuse with actual charged original fallback. Public module bytes exact; no production implementation/default/state/codec change.',
        physical_accounting='Accepted full17022,firsthalf13694,secondhalf14201include geometry, original failed arrival preflight, provider and final vertical guard. Original bypass direct-half15983. Each <=20000independently, no pooling/refund/reset. Mandatory fresh final source and independent cell/total inventory gates retained.',
        rollback='Reduced cap17019causes genuine active full source refusal17020with4reused columns and10completed original source calls; exact accepted native owner/no candidate. Same-workspace smaller retry, separate-process direct smaller retry and own refusal-file cold retry all reproduce identical young-derivative-bound refusal6082work/no candidate/exact origin. A separate original-source bypass reproduces the same smaller refusal without any SAT FD reuse, so it is not shown to be a rollback defect or introduced by this optimization.',
        independent_ledger_scope='Decimal100 actual theta stock increments, incumbent uniform hydraulic face and actual reported sources for3successful full/half physical proposals plus original bypass full half. Source-error amounts included in2e-15per-cell bound. Separate stable-retention+actualmacro inventory oracle passes all3successful candidate proposals. No all-quadrature/global ODE/history certificate.',
        remaining='Before production: dedicated storage-increment sensitivity negative control and lifecycle/reconfiguration binding; original16/32preservation, own64trajectory/cold only after component gates. Diagnose the existing quarter-step growing-young-derivative-bound refusal in the same original context, without a broad campaign. No global temporal/grid/process/canonical/originalday66/fullapplication admission.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status']);print(profiles['O0']['candidate_sha256'])

if __name__=='__main__':run()
