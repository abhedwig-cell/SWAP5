"""Independent Decimal100 chronological source at actually requested birth days."""
import json,struct,time
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'incremental-integrated20'
def load(p):return json.loads(Path(p).read_text())
def tagged(r):return [l.split() for l in r['stderr'].splitlines() if l.lstrip().startswith('ARRIVAL8_')]
def word(v):return struct.pack('<d',float(v)).hex()
def run():
    started=time.perf_counter();profiles={}
    for opt in ('O0','O2'):
        value=load(RAW/(opt+'-arrival-eight-values.json'));cost=load(RAW/(opt+'-arrival-eight-cost.json'))
        native=[];failures=[];source_outputs=[]
        for r,old in zip(value['runs']+value['retry_runs'],cost['runs']+cost['retry_runs']):
            assert r['returncode']==old['returncode'] and r['stdout']==old['stdout'] and r['seconds']<20
            extra=[t for t in tagged(r) if t[0]!='ARRIVAL8_INPUT'];base=tagged(old)
            assert len(extra)==len(base) and all(t[:len(b)]==b for t,b in zip(extra,base))
            for t in extra:
                if t[0]=='ARRIVAL8_OLD_REFERENCE':
                    assert len(t)==12
                    (native if t[8]=='T' else failures).append(t)
                if t[0] in ('ARRIVAL8_SOURCE','ARRIVAL8_GROWN_SOURCE') and t[5]=='T':source_outputs.append(t)
        base=load(RAW/(opt+'-result.json'));table={}
        for line in base['runs'][0]['stdout'].splitlines():
            t=line.split()
            if t and t[0]=='ARRIVAL_FMR_FRAME' and t[2]=='1':
                key=int(t[1]);row=list(map(float,t[4:]));assert key not in table or table[key]==row;table[key]=row
        frames=[row for _,row in sorted(table.items())];assert len(frames)==15
        assert frames[-1][1]==1+7*2**-20
        inputs=(RAW/(opt+'-input.txt')).read_text().splitlines();assert int(inputs[1])==8
        unique={}
        for t in native:
            key=word(t[4]);v=(word(t[10]),word(t[11]))
            if key in unique:assert unique[key][0]==v,'birth reference must not depend on future boundary-day query'
            else:unique[key]=(v,t)
        with localcontext() as ctx:
            ctx.prec=100;B=lambda x:D.from_float(float(x))
            ts=B(.405);tr=B(.055);alpha=B(.7873493975544719);smax=B(2.129973435840454)
            gamma=D(4)/B(10)*(1-B(.05)).sqrt();volume=B(.95)
            power=lambda z:(z.ln()*alpha).exp() if z else D(0)
            rule=[tuple(map(B,l.split())) for l in inputs[2:10]]
            f=[list(map(B,row)) for row in frames]
            initial=gamma*smax*power((ts-f[0][2])/(ts-tr))*f[0][6]/volume
            completed=[]
            for row in f:
                begin,end,theta0,theta1,c0,c1,wet0,wet1=row
                assert c0==c1==B(.05)
                span=end-begin;parts=[]
                if wet1>wet0:
                    for x,w in rule:
                        u=(x+1)/2;deficit=ts-theta0+(theta0-theta1)*(1-u*u)
                        amplitude=gamma*smax*power(deficit/(ts-tr))*(wet1-wet0)*w*u/volume
                        parts.append((amplitude,span*u*u))
                completed.append(parts)
            independent=[]
            for _,t in unique.values():
                day=B(t[4]);truth=initial*day.sqrt();pieces=1
                for row,parts in zip(f,completed):
                    begin,end,theta0,theta1,c0,c1,wet0,wet1=row
                    if day<=begin:break
                    if not parts:continue
                    if day>=end:
                        for amplitude,age in parts:truth+=amplitude*(day-end+age).sqrt();pieces+=1
                    else:
                        elapsed=day-begin;fraction=elapsed/(end-begin);width=(wet1-wet0)*fraction
                        for x,w in rule:
                            u=(x+1)/2;deficit=ts-theta0+(theta0-theta1)*fraction*(1-u*u)
                            amplitude=gamma*smax*power(deficit/(ts-tr))*width*w*u/volume
                            truth+=amplitude*(elapsed*u*u).sqrt();pieces+=1
                delta=abs(B(t[10])-truth);allowance=B(t[11]);assert delta<=allowance,(t,delta,allowance)
                independent.append(dict(day=t[4],native=t[10],source_error=t[11],positive_pieces=pieces,
                    decimal=str(truth),difference=str(delta)))
        profiles[opt]=dict(native_valid_queries=len(native),partial_failed_queries=len(failures),unique_birth_days=len(unique),
            independent=independent,partial_work=[int(t[6]) for t in failures],valid_source_outputs=source_outputs)
    assert profiles['O0']==profiles['O2']
    elapsed=time.perf_counter()-started;assert elapsed<20
    result=dict(status='ACTUAL_EIGHTH_CHRONOLOGICAL_BIRTH_REFERENCES_WITHIN_ORIGINAL_ERRORS_INDEPENDENT_DECIMAL100',profiles=profiles,
        seconds=elapsed,
        scope='Actual original S7 fifteen chronological frames and frozen8point source rule, reconstructed from exact roundtripping native stdout/input values. Independent Decimal100 positive chronological wall integrals with affine partial theta/wet extent and physical birth ages; completed amplitudes precomputed in highprecision, no native contribution/error value used to construct truth. Every completed actual old_G reference within its original reported error. Same birth day has exact same reference/error words across future boundary-day queries. Actual failed budget queries excluded and their partial work retained. Original costs/status/stdout/native packets and private module ABI unchanged O0/O2; no additional source queries.',
        limitations='Finite frozen-rule/source-reference qualification only. No complete sourceflux/cell/temporal/grid/fullapplication or formal IEEE/libm/allquadrature proof. Positive support/Ridder/error propagation cannot be omitted when a Darcy envelope is inconclusive. No new approximation, cache or solver repair is implemented by this audit.',
        next='Derive a single owner/config/node/birth-frame/horizon-bound chronological reference interval plan from the existing immutable birth atoms. Separate completed earlier roots from fresh partial affine frame, preserve positive source rule and actual arithmetic/error controls, and propagate any changed source error through gap/crossing/cut/rate gates. Compare actual total preparation/query work, including unused/budget-failed plans, against current direct reference before integration. Keep original16endpoint/32/native/rollback controls and all limits.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/'arrival-eight-values-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'],profiles['O0']['native_valid_queries'],profiles['O0']['unique_birth_days'],elapsed)
if __name__=='__main__':run()
