"""Independent complex boundary samples check the analytic modulus implementation.

These finite samples are implementation controls. The global norm follows
from the explicit disc/branch/Abel inequalities, not from sampling the circle.
"""
import json,time
from pathlib import Path
import mpmath as mp
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from science03_current_group_recurrence import CurrentGroupRecurrence
from science03_hyperbolic_window_context import m
from audit_science03_pooled_stock_native import parse
RAW=PREVIOUS.parent/'smooth-outer'
def run():
    mp.mp.dps=75;started=time.monotonic();native=json.loads((PREVIOUS.parent/'cached-positive-profile/O0-result.json').read_text());data=parse(Path(native['input']).read_bytes())
    record=PREVIOUS.parent/'pooled-reference/O0-result.json';text=json.loads(record.read_text())['runs']['calibrated-8']['stdout'];s=CurrentGroupRecurrence(Path(native['input']).read_bytes(),text)
    outer=json.loads((RAW/'outer-009.json').read_text());ts,tr,sm,alpha,H,diam,p1,p2,M=s.cfg;deficit=ts-mp.mpf(data['frames'][-2]['time'][3])
    gammaq=mp.sqrt(1-sum(s.o.groups[-1][0]['c1'])/H);walls=[4*p/diam*gammaq for p in (p1,p2)];rmax=[mp.sqrt(d['Lq']) for d in s.new]
    charts=[(mp.mpf(0),rmax[1],(0,1)),(rmax[1],rmax[0],(0,))];s.o.pay();nodes,weights=mp.gauss_quadrature(28,'legendre');samples=[]
    for panel in outer['panels']:
        ci=panel['chart'];lo,hi,active=charts[ci];proof=panel['proof'];mid=mp.mpf(proof['mid']);radius=mp.mpf(proof['radius']);modes={t['domain']-1:t['mode'] for t in proof['birth_proofs']}
        for direction in (1,-1,mp.j,-mp.j):
            s.o.pay();z=mid+radius*direction;R=lo+(hi-lo)*z*z*(3-2*z);Rp=(hi-lo)*6*z*(1-z);born=s.q-R*R
            assert abs(R-mp.mpf(proof['root_centre']))<=mp.mpf(proof['root_radius'])+mp.mpf('1e-30')
            assert abs(born-mp.mpf(proof['birth_centre']))<=mp.mpf(proof['birth_radius'])+mp.mpf('1e-30')
            Gamma=mp.sqrt(1-(s.capacity0+s.capacity_slope*(born-s.t0))/H)
            assert abs(Gamma-mp.mpf(proof['Gamma_centre']))<=mp.mpf(proof['Gamma_radius'])+mp.mpf('1e-30')
            W=mp.mpc(0);error=mp.mpf('1e-35')
            for d,domain in enumerate(s.new):
                s.o.pay();W+=s.now[d].c;error+=s.now[d].r
                if ci==1 and d==1:continue # fixed inactive continuation
                L=born-domain['E']
                if modes[d]=='endpoint':
                    Q=(hi-lo)*(1+2*z)*(hi+R);root=(1-z)*mp.sqrt(Q)
                    assert abs(L-(1-z)**2*Q)<mp.mpf('1e-60')
                else:root=mp.sqrt(L)
                value=mp.mpc(0);polyerror=mp.mpf(0)
                for n in range(s.N,-1,-1):
                    s.o.pay();value=value*L+domain['p'][n].c/(n+mp.mpf('1.5'))
                    polyerror=polyerror*abs(L)+domain['p'][n].r/(n+mp.mpf('1.5'))
                contribution=domain['K'].c*L*root*value;W-=contribution
                norm=mp.mpf(s.proof[d]['norm']);ratio=abs(L)/domain['rho'];assert ratio<1
                tail=domain['K'].upper()*abs(L)**mp.mpf('1.5')*norm*ratio**(s.N+1)/((s.N+mp.mpf('2.5'))*(1-ratio))
                error+=abs(L*root)*(domain['K'].upper()*polyerror+domain['K'].r*abs(value))+tail
            delta=R*R
            for pref in s.old:
                value=mp.mpc(0)
                for x,w in zip(nodes,weights):
                    s.o.pay();t=s.q-delta*(x+1)/2;gamma=mp.sqrt(1-(s.capacity0+s.capacity_slope*(t-s.t0))/H)
                    value+=w*gamma/(2*mp.sqrt(t))
                W+=pref*delta*value/2
                r=abs(delta)*mp.mpf('1.5625');assert s.q>r
                norm=mp.sqrt(gammaq**2+abs(s.capacity_slope)/H*r)/(2*mp.sqrt(s.q-r))
                error+=4*abs(delta*pref)*norm*mp.mpf(4)**(-56)/(1-mp.mpf('.25'))+mp.mpf('1e-35')
            gap=deficit+W
            assert abs(gap-mp.mpf(proof['gap_centre']))<=mp.mpf(proof['gap_radius'])+error
            gmin=mp.mpf(proof['gap_centre'])-mp.mpf(proof['gap_radius']);assert gmin>0
            values=[]
            for d in active:
                s.o.pay();A,B,C,D=map(m,s.context.raw[-1][2][d]);capacity=C+(born-s.t0)/s.span*D;Fd=(B*C-A*D)/(s.span*capacity**2)
                value=walls[d]*sm*(gap/(ts-tr))**alpha*Fd*H*Rp
                propagated=walls[d]*sm/(ts-tr)**alpha*alpha*gmin**(alpha-1)*abs(Fd*H*Rp)*error
                modulus=mp.mpf(proof['domain_moduli'][d]);assert abs(value)<=modulus+propagated
                values.append(dict(domain=d+1,absolute_value=str(abs(value)),norm_bound=str(modulus),numeric_enclosure_error=str(propagated)))
            samples.append(dict(chart=ci,panel_left=panel['left'],panel_right=panel['right'],direction=str(direction),gap_distance=str(abs(gap-mp.mpf(proof['gap_centre']))),gap_radius=proof['gap_radius'],values=values))
    result=dict(status='ALL48_SELECTED_COMPLEX_BOUNDARY_IMPLEMENTATION_CONTROLS_PASS',samples=samples,work=s.o.work,seconds=time.monotonic()-started,
        source_sha256=sha(__file__),input_sha256=sha(native['input']),record_sha256=sha(record),base_sha256=sha(Path(__file__).with_name('science03_current_group_series.py')),scope='Supplementary finite complex checks of the guarded analytic inequalities, not an independent proof from samples.',full_macro_goal_achieved=False)
    assert result['work']<=20000 and result['seconds']<20
    i=1
    while (RAW/f'contours-{i:03d}.json').exists():i+=1
    (RAW/f'contours-{i:03d}.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],result['work'],result['seconds'])
if __name__=='__main__':run()
