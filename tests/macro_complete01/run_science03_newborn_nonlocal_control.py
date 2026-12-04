"""A Darcy-winning domain still produces the common theoretical clock."""
import json,time
from pathlib import Path
import mpmath as mp
from run_science03 import sha
from run_science03_cold_material import PREVIOUS
from science03_current_group_recurrence import CurrentGroupRecurrence
from science03_hyperbolic_window_context import m
from audit_science03_pooled_stock_native import parse
RAW=PREVIOUS.parent/'newborn-max'
def run():
    mp.mp.dps=75;started=time.monotonic();native=json.loads((PREVIOUS.parent/'cached-positive-profile/O0-result.json').read_text());input=Path(native['input']);data=parse(input.read_bytes())
    record=PREVIOUS.parent/'pooled-reference/O0-result.json';text=json.loads(record.read_text())['runs']['calibrated-8']['stdout'];s=CurrentGroupRecurrence(input.read_bytes(),text)
    owner=json.loads((RAW/'max-002.json').read_text());chart=owner['charts'][1];assert chart['active']==[0] and chart['reference_active']==[0,1]
    s.o.pay();R=(mp.mpf(chart['lo'])+mp.mpf(chart['hi']))/2;delta=R*R;reference,error=s.evaluate_delta(delta)
    s.o.pay();domain=s.new[1];omitted=s.now[1]-s.integrated(domain,domain['Lq']-delta);assert omitted.c>omitted.r
    ts,tr,sm,alpha,H,diam,p1,p2,M=s.cfg;deficit=ts-mp.mpf(data['frames'][-2]['time'][3]);wall=4*p1/diam*mp.sqrt(1-sum(s.o.groups[-1][0]['c1'])/H)
    s.o.pay();A,B,C,D=map(m,s.context.raw[-1][2][0]);f=(s.q-delta-s.t0)/s.span;Fd=(B*C-A*D)/(s.span*(C+f*D)**2)
    correct=wall*sm*((deficit+reference)/(ts-tr))**alpha*Fd*H
    wrong=wall*sm*((deficit+reference-omitted.c)/(ts-tr))**alpha*Fd*H
    difference=abs(correct-wrong);assert difference>mp.mpf('1e-3') and omitted.c>mp.mpf('1e-3')
    result=dict(status='DARCY_WINNER_REFERENCE_PRODUCTION_OMISSION_REJECTED',root=str(R),physical_domains=chart['active'],reference_domains=chart['reference_active'],
        omitted_reference=str(omitted.c),correct_phi=str(correct),wrong_phi=str(wrong),difference=str(difference),work=s.o.work,seconds=time.monotonic()-started,
        scope='Isolated deliberate wrong-reference negative control only; no incorrect runtime/source is activated.',source_sha256=sha(__file__),input_sha256=sha(input),record_sha256=sha(record),full_macro_goal_achieved=False)
    assert result['work']<=20000 and result['seconds']<20
    i=1
    while (RAW/f'nonlocal-{i:03d}.json').exists():i+=1
    (RAW/f'nonlocal-{i:03d}.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'],result['difference'],result['work'])
if __name__=='__main__':run()
