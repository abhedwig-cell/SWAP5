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
    call require(result%completed.and.candidate%ready(),'shorter grown full-half split qualified')
    call get_state(committed,after);call same(initial,after,'uncommitted shorter trial leaves owner exact')
    block
      type(fmr_serialized_physical_observation_t)::short_obs
      short_obs=backend%observation()
      write(*,*)'ARRIVAL_FMR_SHORTER_SPLIT_QUALIFIED ',short_obs%macropore_material_work_used, &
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
    # The current producer now qualifies the formerly refused grown split.
    # Historical negative audits remain immutable in their original archives.
    from run_science03_grown_cold import audit_records
    return audit_records(opt,path,runs,accepted_kind='static')


if __name__=='__main__':
    if sys.argv[1]=='generate':PROBE.write_text(generated_probe())
    elif len(sys.argv)==2:build(sys.argv[1])
    else:route(sys.argv[1])
