"""Literal phase refusal then direct smaller retry, from the exact own checkpoint."""
import json
import os
import sys
from pathlib import Path
import run_science03_cold_material as cold
from run_science03 import COMPILER,command,sha

PRODUCTION=os.environ.get('SWAP5_REFINE_RETRY_PRODUCTION')=='1'
RAW=cold.PREVIOUS.parent/('refine-retry-integrated' if PRODUCTION else 'refine-retry');RAW.mkdir(exist_ok=True)
PARENT=cold.PREVIOUS.parent/'time-refine18'
PROBE=Path(__file__).with_name('science03_refine_retry_probe.f90')
MAIN='''
  call read_fmr_macropore_material_restart(trim(capsule),column,template,p%parameter_set_id,p%macropore,cold_owner,status)
  call require(status==MACRO_FILE_OK,'literal refinement own checkpoint')
  call get_state(cold_owner,after)
  time=after%macropore%material_history%accepted_day
  call require(time==1d0+dt,'literal accepted refusal start')
  select case(trim(mode))
  case('reject-retry')
    j=1
    call trial_commit(backend,cold_owner,time,dt,.false.)
  case('direct')
  case default
    error stop 'refined retry mode'
  end select
  j=2
  call trial_commit(backend,cold_owner,time,dt/2,.true.)
  call write_fmr_macropore_material_restart(trim(output)//'/retry.bin',column,template,p%parameter_set_id, &
    p%macropore,cold_owner,status)
  call require(status==MACRO_FILE_OK,'literal smaller retry committed native file')
  write(*,*)'REFINE_SMALLER_RETRY_PASS'
'''


def generated_probe():
    s=Path(__file__).with_name('science03_time_refine18_probe.f90').read_text()
    s=s.replace('science03_time_refine_probe','science03_refine_retry_probe')
    a=s.index('  select case(trim(mode))');b=s.index('\ncontains\n',a)
    s=s[:a]+MAIN+s[b:]
    s=s.replace('subroutine trial_commit(worker,owner,t0)','subroutine trial_commit(worker,owner,t0,step_dt,commit_it)')
    s=s.replace('    real(real64),intent(in)::t0','    real(real64),intent(in)::t0,step_dt\n    logical,intent(in)::commit_it')
    # Only the trial helper owns t0; literal dt above remains the failed proposal.
    s=s.replace('t0+dt','t0+step_dt')
    marker="    call require(result%status==CANONICAL_STATUS_COMPLETED.and.result%completed,'trial completed')"
    assert s.count(marker)==1
    s=s.replace(marker,"""    if(.not.commit_it)then
      call require(.not.result%completed.and..not.candidate%ready(),'genuine literal phase refusal')
      call get_state(owner,unchanged);call same(before,unchanged,'literal refusal owner unchanged')
      write(*,*)'REFINE_LITERAL_PHASE_REFUSAL_PASS'
      return
    endif
"""+marker)
    return s


def build(opt):
    assert PROBE.read_text()==generated_probe()
    cold.RAW=RAW;cold.PROBE=PROBE;cold.generated_probe=lambda:PROBE.read_text()
    cold.build(opt,'worker-science03-refine-retry')
    b=json.loads((RAW/(opt+'-build.json')).read_text())
    if PRODUCTION:
        b['candidate_replacements']=[]
        (RAW/(opt+'-candidate-build.json')).write_text(json.dumps(b,indent=2)+'\n')
        return
    prior=json.loads((PARENT/(opt+'-adjacent-candidate.json')).read_text())
    replacements={e['original']:e for e in prior['replacements']}
    objects=[]
    for e in b['objects']:
        candidate=replacements.get(e['source'])
        if candidate:
            assert candidate['original_sha256']==e['source_sha256']
            assert sha(candidate['source'])==candidate['source_sha256']
            assert sha(candidate['object'])==candidate['object_sha256']
            objects.append(candidate['object'])
        else:objects.append(e['object'])
    exe=Path(b['executable']).with_name('candidate.exe')
    link=command([COMPILER,'-'+opt,*objects,'-o',exe],exe.parent);assert link['returncode']==0,link
    b['original_executable']=b['executable'];b['original_executable_sha256']=b['executable_sha256']
    b.update(executable=str(exe),executable_sha256=sha(exe),candidate_replacements=list(replacements.values()),candidate_link=link)
    (RAW/(opt+'-candidate-build.json')).write_text(json.dumps(b,indent=2)+'\n')


def route(opt):
    b=json.loads((RAW/(opt+'-candidate-build.json')).read_text());assert sha(b['executable'])==b['executable_sha256']
    previous=json.loads((PARENT/(opt+'-result.json')).read_text())
    capsule=Path(previous['folder'])/'checkpoint.bin'
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1'
    index=1
    while (RAW/f'{opt}-run{index:03d}').exists():index+=1
    folder=RAW/f'{opt}-run{index:03d}';folder.mkdir();runs=[]
    for mode in ('reject-retry','direct'):
        dest=folder/mode;dest.mkdir()
        native=command([b['executable'],PARENT/(opt+'-input.txt'),mode,capsule,dest],dest);runs.append(native)
        (RAW/(opt+'-progress.json')).write_text(json.dumps(dict(folder=str(folder),runs=runs),indent=2)+'\n')
    completed=all(r['returncode']==0 for r in runs)
    result=dict(status='REFINE_TRUE_PHASE_REFUSAL_ROLLBACK_SMALLER_RETRY_EXACT' if completed else 'REFINE_SMALLER_RETRY_REQUIRES_DIAGNOSIS',
        folder=str(folder),runs=runs,executable_sha256=sha(b['executable']),checkpoint_sha256=sha(capsule),
        candidate_test_only=not PRODUCTION,full_macro_goal_achieved=False)
    if completed:
        assert (folder/'reject-retry/retry.bin').read_bytes()==(folder/'direct/retry.bin').read_bytes()
        result['retry_sha256']=sha(folder/'direct/retry.bin')
    for r in runs:
        for before in Path(r['argv'][-1]).glob('step*-before.bin'):
            assert before.read_bytes()==before.with_name(before.name.replace('-before','-after')).read_bytes()
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(opt,result['status'])
    for r in runs:print('\n'.join(l for l in r['stdout'].splitlines() if l.lstrip().startswith(('REFINE_','FMR_SOURCE'))))


if __name__=='__main__':
    if sys.argv[1]=='generate':PROBE.write_text(generated_probe())
    elif len(sys.argv)==2:build(sys.argv[1])
    else:route(sys.argv[1])
