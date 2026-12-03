"""One fixed-endpoint time refinement; literal FMR controls and own cold owner."""
import json
import os
import sys
from pathlib import Path
import run_science03_grown_cold as previous
import run_science03_cold_material as cold
from run_science03 import command,sha

EXPONENT=int(os.environ.get('SWAP5_REFINE_EXPONENT','17'))
assert EXPONENT in (17,18,19,20)
STEPS=2**(EXPONENT-15)
SUFFIX='' if EXPONENT==17 else str(EXPONENT)
RAW=cold.PREVIOUS.parent/('time-refine'+SUFFIX);RAW.mkdir(exist_ok=True)
PROBE=Path(__file__).with_name('science03_time_refine'+SUFFIX+'_probe.f90')
MAIN='''
  select case(trim(mode))
  case('write')
    do j=1,4
      call trial_commit(backend,committed,1d0+real(j-1,real64)*dt)
      if(j==1)then
        call write_fmr_macropore_material_restart(trim(capsule),column,template,p%parameter_set_id,p%macropore,committed,status)
        call require(status==MACRO_FILE_OK,'refined first-step own checkpoint')
      endif
      write(stepfile,'(A,"/step",I3.3,".bin")')trim(output),j
      call write_fmr_macropore_material_restart(trim(stepfile),column,template,p%parameter_set_id,p%macropore,committed,status)
      call require(status==MACRO_FILE_OK,'refined own accepted step')
    enddo
    call get_state(committed,after)
    call require(after%macropore%material_history%accepted_day==1d0+2d0**(-15),'fixed refined endpoint')
    call require(all(after%water_content==.405d0).and.all(after%macropore%material_history%activation_epoch==0), &
      'fixed endpoint SAT phase')
    call write_fmr_macropore_material_restart(trim(output)//'/final.bin',column,template,p%parameter_set_id,p%macropore,committed,status)
    call require(status==MACRO_FILE_OK,'refined direct final')
    write(*,*)'TIME_REFINE_WRITE_PASS'
  case('read')
    call read_fmr_macropore_material_restart(trim(capsule),column,template,p%parameter_set_id,p%macropore,cold_owner,status)
    call require(status==MACRO_FILE_OK,'refined first-step fresh native read')
    do j=2,4
      call trial_commit(backend,cold_owner,1d0+real(j-1,real64)*dt)
      write(stepfile,'(A,"/step",I3.3,".bin")')trim(output),j
      call write_fmr_macropore_material_restart(trim(stepfile),column,template,p%parameter_set_id,p%macropore,cold_owner,status)
      call require(status==MACRO_FILE_OK,'refined restored accepted step')
    enddo
    call write_fmr_macropore_material_restart(trim(output)//'/final.bin',column,template,p%parameter_set_id,p%macropore,cold_owner,status)
    call require(status==MACRO_FILE_OK,'refined restored final')
    write(*,*)'TIME_REFINE_READ_PASS'
  case default
    error stop 'refinement mode'
  end select
'''
COMPARE='''
  subroutine same_files(a,b)
    character(*),intent(in)::a,b
    integer::sa,sb,unit
    integer(int8),allocatable::ba(:),bb(:)
    inquire(file=a,size=sa);inquire(file=b,size=sb)
    call require(sa>0.and.sa==sb,'complete accepted native size unchanged')
    allocate(ba(sa),bb(sb))
    open(newunit=unit,file=a,access='stream',form='unformatted',status='old');read(unit)ba;close(unit)
    open(newunit=unit,file=b,access='stream',form='unformatted',status='old');read(unit)bb;close(unit)
    call require(all(ba==bb),'complete accepted native bytes unchanged by trial')
  end subroutine
'''


def generated_probe():
    s=previous.generated_probe().replace('science03_grown_cold_probe','science03_time_refine_probe')
    s=s.replace('only:int64,real64','only:int8,int64,real64',1).replace('dt=2d0**(-16)',f'dt=2d0**(-{EXPONENT})',1)
    s=s.replace('  character(2048)::path,mode,capsule,output','  character(2048)::path,mode,capsule,output,stepfile')
    a=s.index('  select case(trim(mode))');b=s.index('\ncontains\n',a)
    s=s[:a]+MAIN.replace('j=1,4',f'j=1,{STEPS}').replace('j=2,4',f'j=2,{STEPS}')+s[b:]
    s=s.replace('contains\n','contains\n'+COMPARE,1)
    marker='    call worker%run_trial(column,template,p,owner,forcing,config,t0,t0+dt,checkpoint,result,candidate,diagnostics)'
    assert s.count(marker)==1
    s=s.replace('    type(fmr_serialized_physical_observation_t)::obs',
        '    type(fmr_serialized_physical_observation_t)::obs\n    character(2048)::before_path,after_path')
    s=s.replace(marker,'''    call write_fmr_macropore_material_restart(trim(output)//'/before-trial.bin',column,template,p%parameter_set_id, &
      p%macropore,owner,status)
    call require(status==MACRO_FILE_OK,'complete before-trial native owner')
'''+marker+'''
    call write_fmr_macropore_material_restart(trim(output)//'/after-trial.bin',column,template,p%parameter_set_id, &
      p%macropore,owner,status)
    call require(status==MACRO_FILE_OK,'complete after-trial native owner')
    call same_files(trim(output)//'/before-trial.bin',trim(output)//'/after-trial.bin')
    write(*,*)'REFINE_ADMISSION ',t0,t0+dt,result%status,result%completed,candidate%ready(),result%mass%complete, &
      diagnostics%max_temporal_indicator,diagnostics%min_accepted_substep_duration,diagnostics%max_accepted_substep_duration
    if(.not.result%completed)then
      call require(.not.candidate%ready(),'refused refinement exposes no candidate')
      call write_fmr_macropore_material_restart(trim(output)//'/refusal-owner.bin',column,template,p%parameter_set_id, &
        p%macropore,owner,status)
      call require(status==MACRO_FILE_OK,'refined refusal exact accepted owner')
    endif
''')
    s=s.replace("    call write_fmr_macropore_material_restart(trim(output)//'/before-trial.bin'", 
        "    write(before_path,'(A,\"/step\",I3.3,\"-before.bin\")')trim(output),j\n"+
        "    write(after_path,'(A,\"/step\",I3.3,\"-after.bin\")')trim(output),j\n"+
        "    call write_fmr_macropore_material_restart(trim(before_path)")
    s=s.replace("trim(output)//'/after-trial.bin'",'trim(after_path)')
    s=s.replace("trim(output)//'/before-trial.bin'",'trim(before_path)')
    s=s.replace("    call require(all(unchanged%macropore%material_history%activation_epoch==0),'arrival closed phases preserved')",
        "    call require(unchanged%macropore%ready(),'refined accepted macro owner ready')")
    s=s.replace("    call require(all(unchanged%water_content==.405d0),'arrival SAT stocks preserved')",
        "    call require(unchanged%macropore%material_history%accepted_day==t0+dt,'refined accepted physical clock')")
    return s


def build(opt):
    assert PROBE.read_text()==generated_probe()
    cold.RAW=RAW;cold.PROBE=PROBE;cold.generated_probe=lambda:PROBE.read_text()
    cold.build(opt,'worker-science03-time-refine'+SUFFIX)


def route(opt):
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1'
    b=json.loads((RAW/(opt+'-build.json')).read_text());assert sha(b['executable'])==b['executable_sha256']
    for e in b['objects']:assert sha(cold.REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    p=RAW/(opt+'-input.txt');p.write_text((cold.PREVIOUS/(opt+'-fmr-input.txt')).read_text()+'0 -.5 .5\n')
    index=1
    while (RAW/f'{opt}-run{index:03d}').exists():index+=1
    folder=RAW/f'{opt}-run{index:03d}';folder.mkdir();runs=[]
    for mode in ('write','read'):
        if mode=='read' and not (folder/'checkpoint.bin').exists():break
        dest=folder/mode;dest.mkdir()
        r=command([b['executable'],p,mode,folder/'checkpoint.bin',dest],dest);runs.append(r)
        (RAW/(opt+'-progress.json')).write_text(json.dumps(dict(folder=str(folder),runs=runs),indent=2)+'\n')
    completed=len(runs)==2 and all(r['returncode']==0 for r in runs)
    result=dict(status='REFINED_OWN_FMR_AND_COLD_EXACT' if completed else 'REFINEMENT_REFUSED_REQUIRES_DIAGNOSIS',
        folder=str(folder),runs=runs,executable_sha256=b['executable_sha256'],input_sha256=sha(p),
        step_duration=2**-EXPONENT,steps=STEPS,fixed_end=1+2**-15,temporal_tolerance_unchanged=1,material_work_limit=20000,
        route_limit_seconds=20,original_periods_launched=0,full_macro_goal_achieved=False)
    if completed:
        assert (folder/'write/final.bin').read_bytes()==(folder/'read/final.bin').read_bytes()
        result['final_sha256']=sha(folder/'write/final.bin')
    for r in runs:
        dest=Path(r['argv'][-1])
        for before in dest.glob('step*-before.bin'):
            assert before.read_bytes()==before.with_name(before.name.replace('-before','-after')).read_bytes()
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(opt,result['status'])
    for r in runs:
        print('\n'.join(l for l in r['stdout'].splitlines() if l.lstrip().startswith(('REFINE_ADMISSION','FMR_SOURCE','FMR_TRIAL'))))


if __name__=='__main__':
    if sys.argv[1]=='generate':PROBE.write_text(generated_probe())
    elif len(sys.argv)==2:build(sys.argv[1])
    else:route(sys.argv[1])
