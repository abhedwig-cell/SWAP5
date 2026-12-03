"""Independent prepared-state inventory, active refusal/retry and source policy."""
import json,struct,math
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03_cold_material import PREVIOUS
from run_science03 import sha
ROOT=PREVIOUS.parent;RAW=ROOT/'two-sided-location20'

def load(p):return json.loads(Path(p).read_text())
def macro(path):
    data=Path(path).read_bytes();nwords=len(data)//8;ints=struct.unpack('<'+'q'*nwords,data);reals=struct.unpack('<'+'d'*nwords,data)
    assert ints[0]==int('53354D4857303031',16) and ints[1]==2 and ints[2:4]==(1,2)
    nd,n=ints[2:4];p=7+nd;count=nd*n;h=p+5*count+n
    return dict(capacity=reals[p+3*count:p+4*count],water=reals[p+4*count:p+5*count],
        dynamic=reals[p+5*count:p+5*count+n],day=reals[h+5],epochs=ints[h+6:h+6+n],sha256=sha(path))

def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));inv=load(ROOT/'two-sided-inventory20'/(opt+'-result.json'))
        retry=load(ROOT/'two-sided-retry20'/(opt+'-result.json'));receipt=load(ROOT/'two-sided-receipt20'/(opt+'-result.json'))
        assert len(r['build']['objects'])==43
        statuses={};states=[]
        for key,rn in r['runs'].items():
            assert rn['returncode']==0 and rn['seconds']<20
            lines=[l.split() for l in rn['stdout'].splitlines() if l.strip()];s=lines[0];value=lines[1]
            statuses[key]=dict(status=s,values=value)
            if not key.startswith('two-sided'):
                assert s[3:8]==['F','F','2','grown-past-zero-crossing','20001']
                continue
            assert s[3:7]==['T','T','1','located-prepared-not-published']
            which=int(s[2]);work=int(s[7]);assert work=={1:14726,2:14506}[which] and s[8:]==['4','0']
            cert=lines[2];assert cert[:2]==['BOUNDED_LOCATION_CERTIFICATE','4']
            assert math.nextafter(float(value[1]),math.inf)==float(value[2])
            assert float(cert[2])>float(value[3]) and float(cert[3])<-float(value[3])
            assert lines[3]==['BOUNDED_LOCATION_LATE_REFUSAL',str(work-1),str(work)]
            assert lines[4]==['BOUNDED_LOCATION_NATIVE_OWNER_EXACT']
            invrun=inv['runs'][key];rr=retry['runs'][key]
            assert invrun['returncode']==rr['returncode']==0 and max(invrun['seconds'],rr['seconds'])<20
            assert invrun['stdout']==rn['stdout']
            filtered='\n'.join(l for l in rr['stdout'].splitlines() if not l.lstrip().startswith('TWO_SIDED_RETRY_AFTER_LATE_REFUSAL'))+'\n'
            assert filtered==rn['stdout']
            if which==1:assert 'TWO_SIDED_RETRY_AFTER_LATE_REFUSAL        14506           4' in rr['stdout']
            folder=Path(inv['folder']);before=macro(Path(r['anchor']['folder'])/'prefix-macro.bin')
            left=macro(folder/f'left-macro-{which}.bin');right=macro(folder/f'right-macro-{which}.bin')
            assert left['water']==right['water'] and left['capacity']==right['capacity']==before['capacity']
            assert left['epochs']==(1,0) and right['epochs']==(0,0)
            assert left['day']==right['day']==float(value[2])
            assert left['dynamic']==right['dynamic']==before['dynamic']
            v=struct.unpack('<19d',(folder/f'inventory-record-{which}.bin').read_bytes())
            projection=struct.unpack('<5d',(Path(r['anchor']['folder'])/'prefix-matrix.bin').read_bytes())
            with localcontext() as ctx:
                ctx.prec=100;B=lambda x:D.from_float(float(x));F=B(.95);a=B(.09068569631381028);ab=B(1.5114065671225414e-6)
                h0=list(map(B,projection[:2]));theta0=list(map(B,projection[2:4]));h=list(map(B,v[:2]));theta=list(map(B,v[2:4]))
                dt=B(left['day'])-B(before['day']);water0=list(map(B,before['water']));water=list(map(B,left['water']))
                rate=list(map(B,v[8:10]));source_error=B(v[16]);face=F*(h[1]-h[0]-1)
                mass=[F*(theta[i]-theta0[i]) for i in range(2)]
                rows=[mass[0]-dt*(face+rate[0]),mass[1]-dt*(-face+rate[1])]
                macro_row=sum(water[i]-water0[i] for i in range(2))-dt*(1-sum(rate))
                inventory=sum(mass)+sum(water[i]-water0[i] for i in range(2))-dt
                stable_mass=F*ab*(h[0]-h0[0])/((1+a*h[0])*(1+a*h0[0]))
                stable_inventory=stable_mass+sum(water[i]-water0[i] for i in range(2))-dt
                assert max(abs(x) for x in rows)+source_error<D('2e-15')
                assert abs(macro_row)+source_error<D('2e-15') and max(abs(inventory),abs(stable_inventory))<D('2e-14')
                assert v[2:4]==v[6:8] and all(x>=0 for x in v[4:6])
                states.append(dict(which=which,work=work,day=str(B(left['day'])),left_sha256=left['sha256'],right_sha256=right['sha256'],
                    native_stock_inventory_cm=str(inventory),stable_retention_inventory_cm=str(stable_inventory),
                    per_cell_cm=list(map(str,rows)),macro_row_cm=str(macro_row),source_error_cm=str(source_error)))
            for name in ('left-macro','right-macro','inventory-record'):
                p=folder/f'{name}-{which}.bin';copy=Path(retry['folder'])/p.name
                assert p.read_bytes()==copy.read_bytes()
        for name in ('left-macro','right-macro'):
            folder=Path(inv['folder']);assert (folder/f'{name}-1.bin').read_bytes()==(folder/f'{name}-2.bin').read_bytes()
        rn=receipt['native'];assert rn['returncode']==0 and rn['seconds']<20
        assert rn['stdout'].split()==['TWO_SIDED_RECEIPT_POLICY_EXACT_ONESHOT_PASS','16960','1']
        profiles[opt]=dict(statuses=statuses,states=states,receipt_work=16960)
    assert profiles['O0']==profiles['O2']
    result=dict(status='TWO_SIDED_S7_ADJACENT_ROOT_PREPARATION_NATIVE_INVENTORY_AND_ACTIVE_REFUSAL_RETRY_PASS',profiles=profiles,
        scope='Same actual original controlled two-cell S7owner and matrix projection, full2^-20/half2^-21horizons. Explicit default-off numerical policy2, fresh43source ABI, O0checked/trapped and O2exact. Four active two-sided queries, no uncertain-sign fallback. Actual opposite signs remain separated by maximum reported source-plus-native-residual arithmetic error at adjacent native days. Existing per-cell/CP/inventory/source/phase preparation gates pass.',
        native='Only trial preparation snapshots, not a kernel candidate/host commit/FMR file or full model period. Full/half left and right native macro bytes identical; left/right waterstocks equal while epochs close through original production closure. IndependentDecimal100 inventories reconstruct actual native theta/macrostocks/external input and stable retention increment; per-cell sources checked with actual independently reconstructed face. Right-head phase pressure jump does not alter theta or macro stocks.',
        rejection='Genuine active late source/phase preparation budget refusal at14725/14505 leaves no preparation and exact S7owner. Within the full-request process, direct smaller half after that refusal prepares the same native event/pressure as the fresh direct half,14506work. Each physical attempt retains its own original budget, no work pooling/reset within an attempt.',
        policy='Receipt privately binds actual numerical kind0/1/2, full state/context/config/paid prefix and error. Active2mint/consume exact; wrong0/2, wrong1/2, double use and inconsistent bool/explicit policy refuse. Whole native receipt unit16960work. Existing original and one-sided controls still20001refuse in same fresh ABI.',
        limitations='Conditional finite real128/basic/library and physical L/M/E contracts, not formal IEEE/libm/global ODE or spatial convergence. No default/runtime/FMR policy selection, full remaining interval, host publication, own full native restart, full16/32trajectory, canonical/day65/66/full481 or independent application qualification. Existing full194source FMR cache remains stale after public interface/type additions and cannot be reused until completely refreshed.',
        next='Qualify full remaining interval composition through the existing arrival interval/runtime service with explicit policy2. Then complete full current shared ABI, selected own trajectory/native/rollback and original full16/32controls before any longer/original application. Keep original uncertainty/refusal and independent source/inventory controls.',
        automatic_integration_allowed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'],profiles['O0']['states'][0]['native_stock_inventory_cm'])

if __name__=='__main__':run()
