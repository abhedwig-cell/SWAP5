"""Actual shorter FMR full/two-half commit and separate-process own restart."""
import json
import os
import sys
import zlib
from decimal import Decimal as D,localcontext
from pathlib import Path
import run_science03_arrival_cold as parent
import run_science03_cold_material as cold
from run_science03 import command,sha
from run_science03_grown_interval import RAW as NATIVE

RAW=cold.PREVIOUS.parent/'grown-cold';RAW.mkdir(exist_ok=True)
PROBE=Path(__file__).with_name('science03_grown_cold_probe.f90')
BUDGET='''
    call fmr_capture_checkpoint(committed,checkpoint,ok);call require(ok,'grown FMR initial checkpoint')
    p%macropore%owned_material%work_limit=1000
    call backend%run_trial(column,template,p,committed,forcing,config,1d0,1d0+dt,checkpoint,result,candidate,diagnostics)
    call require(.not.result%completed.and..not.candidate%ready(),'genuine grown FMR budget refusal')
    call get_state(committed,after);call same(initial,after,'grown FMR rejection restores original owner')
    call backend%run_trial(column,template,p,committed,forcing,config,1d0,1d0+2*dt,checkpoint,result,candidate,diagnostics)
    call require(.not.result%completed.and..not.candidate%ready(),'larger grown FMR budget refusal')
    call get_state(committed,after);call same(initial,after,'larger FMR refusal restores owner')
    p%macropore%owned_material%work_limit=20000
    write(*,*)'GROWN_FMR_BUDGET_REFUSAL_AND_RETRY'
'''


def generated_probe():
    s=parent.generated_probe()
    assert s.count(parent.BUDGET)==1
    s=s.replace(parent.BUDGET,BUDGET).replace('science03_arrival_cold_probe','science03_grown_cold_probe')
    assert s.count('dt=2d0**(-15)')==1
    return s.replace('dt=2d0**(-15)','dt=2d0**(-16)')


def build(opt):
    assert PROBE.read_text()==generated_probe()
    cold.RAW=RAW;cold.PROBE=PROBE;cold.generated_probe=lambda:PROBE.read_text()
    cold.build(opt,'worker-science03-grown-cold')


def route(opt):
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1'
    b=json.loads((RAW/(opt+'-build.json')).read_text());assert sha(b['executable'])==b['executable_sha256']
    for e in b['objects']:assert sha(cold.REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    p=RAW/(opt+'-input.txt');p.write_text((cold.PREVIOUS/(opt+'-fmr-input.txt')).read_text()+'0 -.5 .5\n')
    index=1
    while (RAW/f'{opt}-run{index:03d}').exists():index+=1
    folder=RAW/f'{opt}-run{index:03d}';folder.mkdir();runs=[]
    for mode in ('write','read'):
        r=command([b['executable'],p,mode,folder/'checkpoint.bin',folder],folder);runs.append(r)
        (RAW/(opt+'-progress.json')).write_text(json.dumps(dict(folder=str(folder),runs=runs),indent=2)+'\n')
        assert r['returncode']==0 and 'COLD_'+mode.upper()+'_PASS' in r['stdout'],r
    assert (folder/'direct.bin').read_bytes()==(folder/'restarted.bin').read_bytes()
    result=dict(status='ACTUAL_SHORTER_FMR_GROWN_COMMIT_AND_OWN_COLD_CONTINUATION_EXACT',folder=str(folder),runs=runs,
        executable_sha256=b['executable_sha256'],input_sha256=sha(p),checkpoint_sha256=sha(folder/'checkpoint.bin'),
        direct_sha256=sha(folder/'direct.bin'),restored_sha256=sha(folder/'restarted.bin'),
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(opt,result['status'])


def audit_records(opt,path,runs,accepted_kind='grown'):
    assert Path(path).read_bytes()==(NATIVE/(opt+'-input.txt')).read_bytes()
    native=json.loads((NATIVE/(opt+'-result.json')).read_text())
    native_lines={s.split()[0]:s.split()[1:] for s in native['native']['stdout'].splitlines() if s.strip()}
    static=json.loads(parent.sealed('SCIENCE03_ARRIVAL_SOURCE_EVIDENCE.zip','raw/'+opt+'-result.json'))
    static_root=static['independent_audit']['cases']['root']
    static_values=list(map(D,static_root['source']))
    static_day=static['independent_audit']['adjacent_native_day_bracket'][1]
    ordinary=json.loads(parent.sealed('SCIENCE03_YOUNG_BOUND_EVIDENCE.zip','raw/young-bound-diagnostic/'+opt+'-oracle-result.json'))
    ordinary=ordinary['cases']['successful-first-half']
    ordinary_rate=D(ordinary['native']['stdout'].split()[7])
    ordinary_input=parent.sealed('SCIENCE03_YOUNG_BOUND_EVIDENCE.zip','raw/young-bound-diagnostic/'+opt+'-successful-first-half-oracle-input.txt').decode().splitlines()
    ordinary_flow=list(map(float,ordinary_input[15].split()))
    source=json.loads(parent.sealed('SCIENCE03_GROWN_SOURCE_EVIDENCE.zip','raw/grown-source/'+opt+'-audit.json'))
    grown_values=list(map(D,source['cases']['5']['native']['stdout'].splitlines()[-1].split()[3:]))
    records=[];closed=[]
    with localcontext() as ctx:
        ctx.prec=80;B=lambda v:D.from_float(float(v));F=B(.95);C=B(.05);E=D('.12')
        a=B(.09068569631381028);ab=B(1.5114065671225414e-6)
        prefix=list(map(B,native_lines['GROWN_PREFIX']));event=list(map(B,native_lines['GROWN_INTERVAL_EVENT']))
        grown_day=B(native_lines['GROWN_INTERVAL_ROOT'][1])
        assert grown_day==B(source['root_audit']['day'])
        for run in runs:
            for line in run['stdout'].splitlines():
                t=line.split()
                if t and t[0]=='ARRIVAL_FMR_CLOSED' and t[1]=='1':
                    expected_day=grown_day if accepted_kind=='grown' else B(static_day)
                    expected_reference=grown_values[0] if accepted_kind=='grown' else static_values[0]
                    assert B(t[4])==expected_day and abs(B(t[5])-expected_reference)<D('2e-19')
                    closed.append(t[1:])
            for line in run['stderr'].splitlines():
                t=line.split()
                if not t or t[0]!='MATERIAL_INTERVAL_DIAGNOSTIC':continue
                assert len(t)==22
                flag,status=map(int,t[1:3]);v=list(map(B,t[3:]));t0,t1=v[:2];dt=t1-t0
                h0=v[2:4];theta0=v[4:6];h=v[6:8];theta=v[8:10];w0=v[10:12];water=v[12:14];rate=v[14:16]
                assert status==(0 if flag else 1)
                wet=water[0]/C;sat_rates=[E*(wet*wet/2-(2-wet)*h[0]),E*(wet+D('.5')-h[1])]
                face=F*(h[1]-h[0]-1)
                mass=[F*(ab*(h[i]-h0[i])/((1+a*h[i])*(1+a*h0[i])) if h[i]<0 and h0[i]<0 else theta[i]-theta0[i]) for i in range(2)]
                kind='SAT'
                if flag:
                    if t0==1:
                        assert h0==[B(-.5),B(.5)] and w0==[B(.04),B(.05)]
                        day=B(static_day);first=day-t0;tail=t1-day
                        dmass=F*(B(.405)-theta0[0]);wet_event=(B(.04)+(day-1-dmass))/C
                        lower_head=(F+E*(wet_event+D('.5')))/(F+E)
                        left_rates=[static_values[4],E*(wet_event+D('.5')-lower_head)]
                        left_face=F*(lower_head-1);kind='static-event'
                    else:
                        assert t0==prefix[0] and theta0==prefix[3:5] and w0==prefix[5:7]
                        day=grown_day;first=day-t0;tail=t1-day
                        left_rates=[grown_values[4],E*(event[4]/C+D('.5')-event[1])]
                        left_face=F*(event[1]-1);kind='grown-event'
                    assert t0<day<=t1
                    expected=[(first*left_rates[i]+tail*sat_rates[i])/dt for i in range(2)]
                    faces=first*left_face+tail*face
                elif all(x==B(.405) for x in theta0+theta):
                    expected=sat_rates;faces=dt*face
                else:
                    assert t0==1 and t1==prefix[0] and float(h[0])==ordinary_flow[0]
                    assert float(water[0]/C)==ordinary_flow[1] and float(dt)==ordinary_flow[-1]
                    assert float(theta[0])==float(ordinary_input[13].split()[3])
                    expected=[ordinary_rate,sat_rates[1]];faces=dt*face;kind='ordinary-half'
                assert max(abs(rate[i]-expected[i]) for i in range(2))<D('2e-15')
                rows=[mass[0]-faces-dt*expected[0],mass[1]+faces-dt*expected[1]]
                macro=sum(water[i]-w0[i] for i in range(2))-dt*(1-sum(expected))
                inventory=sum(mass)+sum(water[i]-w0[i] for i in range(2))-dt
                assert max(map(abs,[*rows,macro,inventory]))<D('2e-15')
                records.append(dict(kind=kind,begin=str(t0),end=str(t1),actual_pressure=list(map(str,h)),
                    independent_rates=list(map(str,expected)),per_cell_residual_cm=list(map(str,rows)),
                    macro_residual_cm=str(macro),inventory_cm=str(inventory)))
    assert closed and len(records)>=12
    assert sum(r['kind']=='grown-event' for r in records)>=1
    files={}
    for name in ('checkpoint.bin','direct.bin','restarted.bin'):
        path=Path(runs[0]['argv'][-1])/name;data=path.read_bytes()
        assert int.from_bytes(data[-4:],'little')==zlib.crc32(data[:-4])
        files[name]=dict(sha256=sha(path),bytes=len(data),crc32_verified=True)
    return dict(records=records,actual_closed_epochs=closed,files=files,
        scope='Actual FMR static/grown/ordinary/SAT invocations identified by original source-state/time guards, not saturated theta guesses. Host commit membership is established by writer chronology and actual closed epoch records. SHA-verified independent real128 sources and Decimal80 actual-head storage increments, signed SAT rows, integrated faces and inventories. No global ODE/IEEE/all-quadrature/application claim.')


def audit(opt):
    result=json.loads((RAW/(opt+'-result.json')).read_text())
    result['independent_audit']=audit_records(opt,RAW/(opt+'-input.txt'),result['runs'])
    assert len(result['independent_audit']['records'])==12
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(opt,'FMR_GROWN_ALL_ACTUAL_PROPOSAL_SOURCES_ROWS_INVENTORY_AND_CRC_PASS')


if __name__=='__main__':
    if sys.argv[1]=='generate':PROBE.write_text(generated_probe())
    elif len(sys.argv)==2:build(sys.argv[1])
    elif sys.argv[2]=='audit':audit(sys.argv[1])
    else:route(sys.argv[1])
