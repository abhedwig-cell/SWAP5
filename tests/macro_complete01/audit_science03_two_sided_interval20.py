"""Independent interval ledgers, SAT wall equations and component cold bytes."""
import json,struct
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03_cold_material import PREVIOUS
from run_science03 import sha
from audit_science03_two_sided_location20 import macro
ROOT=PREVIOUS.parent;RAW=ROOT/'two-sided-interval20'

def load(p):return json.loads(Path(p).read_text())
def run():
    profiles={}
    for opt in ('O0','O2'):
        r=load(RAW/(opt+'-result.json'));folder=Path(r['folder']);assert len(r['build']['objects'])==46
        initial=macro(Path(r['anchor']['folder'])/'prefix-macro.bin')
        p0=struct.unpack('<5d',(Path(r['anchor']['folder'])/'prefix-matrix.bin').read_bytes())
        states=[];native_lines={}
        for key,rn in r['runs'].items():
            assert rn['returncode']==0 and rn['seconds']<20
            native_lines[key]=rn['stdout']
            lines=[l.split() for l in rn['stdout'].splitlines() if l.strip()]
            if not key.startswith('two-sided'):
                assert lines[0][3:]==['F','F','2','grown-past-zero-crossing','20001'];continue
            if key.endswith('-cold'):
                assert lines[0]==['TWO_SIDED_SAT_CONTINUATION','T','1','538','none'];continue
            which=int(lines[0][1]);assert lines[0][2:]==['2','T','T','1','composed-not-published',str({1:15288,2:15068}[which])]
            out=folder/key;end=macro(out/'final-macro.bin');cend=macro(out/'direct-macro.bin')
            values=struct.unpack('<21d',(out/'interval-record.bin').read_bytes())
            matrix=struct.unpack('<5d',(out/'final-matrix.bin').read_bytes())
            assert values[:4]==matrix[:4] and end['epochs']==cend['epochs']==(0,0)
            assert end['capacity']==initial['capacity']==cend['capacity'] and end['dynamic']==initial['dynamic']
            for kind in ('macro','matrix'):
                assert (out/f'direct-{kind}.bin').read_bytes()==(folder/(key+'-cold')/f'cold-{kind}.bin').read_bytes()
            with localcontext() as ctx:
                ctx.prec=100;B=lambda v:D.from_float(float(v));F=B(.95);C=B(.05);a=B(.09068569631381028);ab=B(1.5114065671225414e-6)
                v=list(map(B,values));t0,t1,event=v[11:14];dt=t1-t0;first=event-t0;last=t1-event
                assert t0==B(initial['day']) and t1==B(end['day']) and first>0 and last>0
                h=v[:2];theta=v[2:4];rate=v[4:6];left_h=v[14:16];left_rate=v[18:20]
                mass=[F*(theta[i]-B(p0[2+i])) for i in range(2)]
                face=first*F*(left_h[1]-left_h[0]-1)+last*F*(h[1]-h[0]-1)
                rows=[mass[0]-face-dt*rate[0],mass[1]+face-dt*rate[1]]
                delta=sum(B(end['water'][i])-B(initial['water'][i]) for i in range(2))
                mr=delta-dt*(1-sum(rate));inventory=sum(mass)+delta-dt
                h0=B(p0[0]);stable=F*ab*(-h0)/(1+a*h0)+delta-dt
                assert max(abs(x) for x in rows)+v[10]<D('2e-15') and abs(mr)+v[10]<D('2e-15')
                assert max(abs(inventory),abs(stable))<D('2e-14') and v[10]==v[20]
                # Independent Youngs wet/dry wall and gravity constraints.
                wet=[B(w)/C for w in end['water']];macro_heads=[wet[0],1+wet[0]]
                dc=8*B(1.5)/B(10)**2
                aa=[dc*(macro_heads[i]*wet[i]-wet[i]*wet[i]/2) for i in range(2)]
                ss=[dc*wet[i]+2*dc*(1-wet[i]) for i in range(2)]
                A=F+ss[0];Bv=F+ss[1];r0=aa[0]-F;r1=aa[1]+F;det=A*Bv-F*F;assert det>0
                expected=[(r0*Bv+F*r1)/det,(A*r1+F*r0)/det]
                pressure_error=[abs(h[i]-expected[i]) for i in range(2)]
                assert max(pressure_error)<128*D(2)**-52*(1+max(abs(x) for x in expected))
                # The short continuation is checked by actual native stocks,
                # not its reported residual or a promise of reproducibility.
                cp=struct.unpack('<5d',(out/'direct-matrix.bin').read_bytes())
                cdt=B(cend['day'])-t1;assert cdt==B(2**-20)
                cinv=F*sum(B(cp[2+i])-theta[i] for i in range(2))+sum(B(cend['water'][i])-B(end['water'][i]) for i in range(2))-cdt
                assert abs(cinv)<D('2e-14')
                states.append(dict(which=which,work=int(lines[0][-1]),begin=str(t0),end=str(t1),event=str(event),
                    stock_inventory_cm=str(inventory),stable_retention_inventory_cm=str(stable),per_cell_cm=list(map(str,rows)),
                    macro_row_cm=str(mr),whole_source_error_cm=str(v[10]),SAT_pressure_difference=list(map(str,pressure_error)),
                    continuation_inventory_cm=str(cinv),final_macro_sha256=end['sha256'],continuation_macro_sha256=cend['sha256']))
        for kind in ('macro','matrix'):
            assert (folder/'two-sided1'/f'retry-{kind}.bin').read_bytes()==(folder/'two-sided2'/f'final-{kind}.bin').read_bytes()
        profiles[opt]=dict(states=states,stdout=native_lines)
    assert profiles['O0']==profiles['O2']
    result=dict(status='TWO_SIDED_S7_FULL_INTERVAL_INVENTORY_ACTIVE_ROLLBACK_RETRY_AND_COMPONENT_COLD_PASS',profiles=profiles,
        scope='Actual original controlled S7full2^-20/half2^-21requests through the existing whole interval/phase-path/provider services. Fresh46source ABI, same20000budget, O0checked/trapped and O2exact. Root14726/14506, phase38, remainder520, fresh wholegates4 ->15288/15068. Whole source error equals left error plus actual remainder error0; unchanged combined per-cell/CP and inventory gates.',
        controls='Original0/one-sided1same20001refusals. True late full/half budget failures15287/15067leave no interval and exact origin. Smaller half after failed full using dirty workspace equals fresh direct half and separate-process direct half native packets. Original codec roundtrip of own final state. One538work closedSATcontinuation compares byte-exact with a new-process component native decode and fresh workspace. This is not a full FMR restart file/host commit.',
        independent='Decimal100 actual native theta/macrostocks/external inflow, fresh first/remainder face composition and per-cell exchange, separate stable retention increment, independent Youngs wet/dry wall/gravity2x2pressure equations, and own continuation inventory. No use of reported residuals as independent inventory truth.',
        reader_correction='Initial component test-reader hardcoded430S7words and thus truncated its own larger final packet. Production codec safely refused. Test reader now reads actual aligned packet length within the existing4194304word cap and checks topology; original source/decoder/budget unchanged. Failed native/raw/source bytes retained.',
        limitations='Controlled two-cell/domain1source context, not originalday65/66field, all macrospecies/options/geometry or full application qualification. Conditional finite native/libm/error contracts, no global IEEE/ODE/grid certificate. Full runtime policy selection, complete current FMR ABI, host candidate/commit/cold file, full16/32trajectory/time/history and canonical/full481/independent applications remain open.',
        next='Forward only explicit default0 numerical source policy through existing owned-material runtime configuration, preserve whole-interval uncertainty in public result, and build complete current FMR dependency ABI before selected host trajectory/restart/full16/32controls. No broadcampaign or changed limits.',
        automatic_integration_allowed=False,original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'],profiles['O0']['states'][0]['stock_inventory_cm'])

if __name__=='__main__':run()
