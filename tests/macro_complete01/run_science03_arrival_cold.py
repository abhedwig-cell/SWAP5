"""Actual FMR full/two-half arrival commit and fresh-process continuation."""
import json
import os
import sys
import hashlib
import zipfile
from decimal import Decimal as D,localcontext
from pathlib import Path
import run_science03_cold_material as cold
import run_science03_mixed_cold as mixed
from run_science03 import command,sha,RECORD

RAW=cold.PREVIOUS.parent/'arrival-cold-native';RAW.mkdir(exist_ok=True)
PROBE=Path(__file__).with_name('science03_arrival_cold_probe.f90')

BUDGET='''
    call fmr_capture_checkpoint(committed,checkpoint,ok);call require(ok,'arrival refusal checkpoint')
    call backend%run_trial(column,template,p,committed,forcing,config,1d0,1d0+dt,checkpoint,result,candidate,diagnostics, &
      trace_accepted_water_flux_substeps=.true.)
    call require(.not.result%completed.and..not.candidate%ready().and.diagnostics%admission_rejections>0, &
      'event route cannot inherit an accepted flux trace')
    call get_state(committed,after);call same(initial,after,'unsupported trace leaves owner exact')
    write(*,*)'ARRIVAL_FMR_UNQUALIFIED_TRACE_REFUSED'
    p%macropore%owned_material%work_limit=15689
    call backend%run_trial(column,template,p,committed,forcing,config,1d0,1d0+dt,checkpoint,result,candidate,diagnostics)
    block
      type(fmr_serialized_physical_observation_t)::failed_obs
      failed_obs=backend%observation()
      write(*,*)'ARRIVAL_FMR_LATE_REFUSAL ',result%completed,candidate%ready(),failed_obs%macropore_material_work_used, &
        failed_obs%macropore_material_failure_stage,failed_obs%solver_status,failed_obs%solver_diagnostics%linear_solves
    end block
    call require(.not.result%completed.and..not.candidate%ready(),'genuine FMR arrival budget refusal')
    call get_state(committed,after);call same(initial,after,'arrival FMR refusal restores owner')
    call backend%run_trial(column,template,p,committed,forcing,config,1d0,1d0+2*dt,checkpoint,result,candidate,diagnostics)
    call require(.not.result%completed.and..not.candidate%ready(),'genuine larger arrival refusal')
    call get_state(committed,after);call same(initial,after,'larger refusal restores owner')
    write(*,*)'ARRIVAL_FMR_LARGER_REFUSAL_AND_SMALLER_RETRY'
    p%macropore%owned_material%work_limit=20000
    call backend%run_trial(column,template,p,committed,forcing,config,1d0,1d0+dt/2,checkpoint,result,candidate,diagnostics)
    call require(.not.result%completed.and..not.candidate%ready(),'shorter full-half split remains unqualified')
    call get_state(committed,after);call same(initial,after,'shorter split refusal restores owner')
    block
      type(fmr_serialized_physical_observation_t)::short_obs
      short_obs=backend%observation()
      write(*,*)'ARRIVAL_FMR_SHORTER_SPLIT_UNQUALIFIED ',short_obs%macropore_material_work_used, &
        short_obs%macropore_material_failure_stage,short_obs%solver_status,short_obs%solver_diagnostics%route
    end block
'''


def generated_probe():
    s=mixed.generated_probe().replace('science03_mixed_cold_probe','science03_arrival_cold_probe')
    s=s.replace('dt=2d0**(-20)','dt=2d0**(-15)')
    s=s.replace('forcing%top_flux=.0864d0;forcing%bottom_flux=-.096d0;', 'forcing%top_flux=0;forcing%bottom_flux=0;')
    s=s.replace('  policy%enabled=.true.;','  policy%owned_material_arrival_enabled=.true.\n  policy%enabled=.true.;',1)
    s=s.replace("all(unchanged%macropore%material_history%activation_epoch==[1_int64,0_int64]),'mixed phases preserved'",
        "all(unchanged%macropore%material_history%activation_epoch==0),'arrival closed phases preserved'")
    s=s.replace("unchanged%water_content(1)<.405d0.and.unchanged%water_content(2)==.405d0,'mixed stocks preserved'",
        "all(unchanged%water_content==.405d0),'arrival SAT stocks preserved'")
    s=s.replace("  case('write')\n", "  case('write')\n"+BUDGET,1)
    s=s.replace("    call trial_commit(backend,committed,1d0)\n", """    call trial_commit(backend,committed,1d0)
    call get_state(committed,after)
    call fmr_new_b110_committed_state(direct_owner,5050303_int64,initial,1d0,ok)
    call require(ok,'fresh direct smaller initial owner')
    call trial_commit(backend,direct_owner,1d0)
    call get_state(direct_owner,continued);call same(after,continued,'FMR direct smaller retry exact')
    write(*,*)'ARRIVAL_FMR_DIRECT_SMALLER_RETRY_EXACT'
""",1)
    s=s.replace("    do i=1,size(unchanged%macropore%material_history%frames)","""    do i=1,size(unchanged%macropore%material_history%closed_epochs)
      associate(c=>unchanged%macropore%material_history%closed_epochs(i))
        write(*,'(A,2I8,3ES27.17)')'ARRIVAL_FMR_CLOSED ',c%node,int(c%epoch_id),c%begin_day,c%end_day,c%reference
      end associate
    enddo
    do i=1,size(unchanged%macropore%material_history%frames)""",1)
    return s.replace('MIXED_FMR_STATE','ARRIVAL_FMR_STATE').replace('MIXED_FMR_FRAME','ARRIVAL_FMR_FRAME')


def build(opt):
    assert PROBE.read_text()==generated_probe()
    cold.RAW=RAW;cold.PROBE=PROBE;cold.generated_probe=lambda:PROBE.read_text()
    cold.build(opt,'worker-science03-arrival-cold')


def route(opt):
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1'
    b=json.loads((RAW/(opt+'-build.json')).read_text());exe=b['executable'];assert sha(exe)==b['executable_sha256']
    for e in b['objects']:
        assert sha(cold.REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    p=RAW/(opt+'-input.txt');p.write_text((cold.PREVIOUS/(opt+'-fmr-input.txt')).read_text()+'0 -.5 .5\n')
    index=1
    while (RAW/f'{opt}-run{index:03d}').exists():index+=1
    folder=RAW/f'{opt}-run{index:03d}';folder.mkdir();checkpoint=folder/'checkpoint.bin';runs=[]
    for mode in ('write','read'):
        r=command([exe,p,mode,checkpoint,folder],folder);runs.append(r)
        (RAW/(opt+'-progress.json')).write_text(json.dumps(dict(folder=str(folder),runs=runs),indent=2)+'\n')
        assert r['returncode']==0 and 'COLD_'+mode.upper()+'_PASS' in r['stdout'],r
    assert (folder/'direct.bin').read_bytes()==(folder/'restarted.bin').read_bytes()
    result=dict(status='ACTUAL_FMR_ARRIVAL_FULL_HALF_COMMIT_ROLLBACK_AND_COLD_CONTINUATION_EXACT',folder=str(folder),runs=runs,
        input_sha256=sha(p),executable_sha256=sha(exe),checkpoint_sha256=sha(checkpoint),
        direct_sha256=sha(folder/'direct.bin'),restored_sha256=sha(folder/'restarted.bin'),
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    result['independent_audit']=audit(opt,p,runs)
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(opt,result['status'])


def sealed(archive,label):
    record=json.loads((RECORD/archive.replace('_EVIDENCE.zip','_PRESERVATION.json')).read_text())
    assert sha(RECORD/archive)==record['sha256']
    with zipfile.ZipFile(RECORD/archive) as z:
        row=next(r for r in json.loads(z.read('MANIFEST.json'))['files'] if r['path']==label)
        owner=row.get('archive',archive)
        if owner==archive:data=z.read(row['member'])
        else:
            owner_record=json.loads((RECORD/owner.replace('_EVIDENCE.zip','_PRESERVATION.json')).read_text())
            assert sha(RECORD/owner)==owner_record['sha256']
            with zipfile.ZipFile(RECORD/owner) as other:data=other.read(row['member'])
        assert hashlib.sha256(data).hexdigest()==row['sha256'];return data


def audit(opt,path,runs):
    parent='SCIENCE03_ARRIVAL_INTERVAL_EVIDENCE.zip'
    assert path.read_bytes()==sealed(parent,'raw/'+opt+'-input.txt')
    old=json.loads(sealed(parent,'raw/'+opt+'-result.json'))
    source=json.loads(sealed('SCIENCE03_ARRIVAL_SOURCE_EVIDENCE.zip','raw/'+opt+'-result.json'))
    root=next(l.split()[3:] for l in old['native']['stdout'].splitlines() if l.startswith('ARRIVAL_SOURCE_ROOT '))
    records=[];closed=[]
    with localcontext() as ctx:
        ctx.prec=80;B=lambda v:D.from_float(float(v));F=B(.95);C=B(.05);E=D('.12')
        event_day=B(root[0]);wet_event=B(root[2])
        left_h=(F+E*(wet_event+D('.5')))/(F+E)
        qleft=D(source['independent_audit']['cases']['root']['source'][4])
        wetlaw=next(l.split()[1:] for l in old['native']['stdout'].splitlines() if l.startswith('ARRIVAL_SOURCE_WET_LAW '))
        wa,wab=map(B,wetlaw[:2])
        left_rates=[qleft,E*(wet_event+D('.5')-left_h)]
        for run in runs:
            for line in run['stdout'].splitlines():
                tok=line.split()
                if tok and tok[0]=='ARRIVAL_FMR_CLOSED' and tok[1]=='1':
                    assert B(tok[4])==event_day
                    theory=D(source['independent_audit']['cases']['root']['source'][0])
                    assert abs(B(tok[5])-theory)<128*D.from_float(sys.float_info.epsilon)*theory
                    closed.append(tok[1:])
            for line in run['stderr'].splitlines():
                tok=line.split()
                if not tok or tok[0]!='MATERIAL_INTERVAL_DIAGNOSTIC':continue
                assert len(tok)==22,tok
                event,status=map(int,tok[1:3]);v=list(map(B,tok[3:]))
                t0,t1=v[:2];dt=t1-t0;h0=v[2:4];theta0=v[4:6];h=v[6:8];theta=v[8:10]
                w0=v[10:12];water=v[12:14];rate=v[14:16]
                assert status==(0 if event else 1)
                wet=water[0]/C
                sat_rates=[E*(wet*wet/2-(2-wet)*h[0]),E*(wet+D('.5')-h[1])]
                face=F*(h[1]-h[0]-1)
                increments=[(wab*(h[i]-h0[i])/((1+wa*h[i])*(1+wa*h0[i]))
                    if h[i]<0 and h0[i]<0 else theta[i]-theta0[i]) for i in range(2)]
                mass=[F*v for v in increments]
                independent_source=True
                if event:
                    assert t0<event_day<=t1
                    first=event_day-t0;tail=t1-event_day
                    expected=[(first*left_rates[i]+tail*sat_rates[i])/dt for i in range(2)]
                    faces=first*F*(left_h-1)+tail*face
                elif all(t==B(.405) for t in theta0+theta):
                    expected=sat_rates;faces=dt*face
                else:
                    # A successful unsaturated sibling inside the explicitly
                    # rejected shorter-split control is not source-promoted.
                    # Independently check its actual native increment/stencil
                    # and ledger; retain its reported source as given.
                    expected=rate;faces=dt*face;independent_source=False
                assert max(abs(rate[i]-expected[i]) for i in range(2))<D('2e-15')
                rows=[mass[0]-faces-dt*rate[0],mass[1]+faces-dt*rate[1]]
                macro=sum(water[i]-w0[i] for i in range(2))-dt*(1-sum(rate))
                inventory=sum(mass)+sum(water[i]-w0[i] for i in range(2))-dt
                assert max(map(abs,[*rows,macro,inventory]))<D('2e-15')
                records.append(dict(event=bool(event),producer_status=status,begin=str(t0),end=str(t1),
                    independent_source=independent_source,
                    actual_pressure=list(map(str,h)),actual_water=list(map(str,water)),
                    per_cell_residual_cm=list(map(str,rows)),macro_residual_cm=str(macro),inventory_cm=str(inventory)))
    assert closed and sum(r['event'] for r in records)>=2 and sum(not r['event'] for r in records)>=4
    return dict(records=records,actual_closed_epochs=closed,
        source_inheritance='SHA-verified preceding real128 source and same literal original input; actual native FMR invocation endpoints/stock and signed SAT constraints independently integrated in Decimal80.',
        scope='Actual full/discarded and half/accepted invocation endpoints are distinguished by time bounds, not inferred from saturated theta. No global IEEE/ODE or full application certificate.')


if __name__=='__main__':
    if sys.argv[1]=='generate':PROBE.write_text(generated_probe())
    elif len(sys.argv)==2:build(sys.argv[1])
    else:route(sys.argv[1])
