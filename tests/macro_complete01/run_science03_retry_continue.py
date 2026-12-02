"""Two own small commits cover precisely the prior refused window, or retain refusal."""
import json
import os
import sys
from pathlib import Path
import run_science03_cold_material as cold
from run_science03 import command,sha

RAW=cold.PREVIOUS.parent/'retry-continue';RAW.mkdir(exist_ok=True)
PARENT=cold.PREVIOUS.parent/'time-refine18'
RETRY=cold.PREVIOUS.parent/'refine-retry-integrated'
PROBE=Path(__file__).with_name('science03_retry_continue_probe.f90')
MAIN='''
  select case(trim(mode))
  case('write')
    call read_fmr_macropore_material_restart(trim(capsule),column,template,p%parameter_set_id,p%macropore,cold_owner,status)
    call require(status==MACRO_FILE_OK,'literal original checkpoint read')
    j=1
    call trial_commit(backend,cold_owner,1d0+2*dt)
    call write_fmr_macropore_material_restart(trim(output)//'/retry.bin',column,template,p%parameter_set_id, &
      p%macropore,cold_owner,status)
    call require(status==MACRO_FILE_OK,'own smaller retry native checkpoint')
  case('read')
    call read_fmr_macropore_material_restart(trim(capsule),column,template,p%parameter_set_id,p%macropore,cold_owner,status)
    call require(status==MACRO_FILE_OK,'own smaller retry checkpoint cold read')
  case default
    error stop 'retry continuation mode'
  end select
  j=2
  call trial_commit(backend,cold_owner,1d0+3*dt)
  call write_fmr_macropore_material_restart(trim(output)//'/continued.bin',column,template,p%parameter_set_id, &
    p%macropore,cold_owner,status)
  call require(status==MACRO_FILE_OK,'own continued native owner')
  write(*,*)'RETRY_CONTINUATION_PASS'
'''


def generated_probe():
    s=Path(__file__).with_name('science03_time_refine18_probe.f90').read_text()
    s=s.replace('science03_time_refine_probe','science03_retry_continue_probe').replace('dt=2d0**(-18)','dt=2d0**(-19)')
    a=s.index('  select case(trim(mode))');b=s.index('\ncontains\n',a)
    return s[:a]+MAIN+s[b:]


def build(opt):
    assert PROBE.read_text()==generated_probe()
    cold.RAW=RAW;cold.PROBE=PROBE;cold.generated_probe=lambda:PROBE.read_text()
    cold.build(opt,'worker-science03-retry-continue')


def route(opt):
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1'
    b=json.loads((RAW/(opt+'-build.json')).read_text());assert sha(b['executable'])==b['executable_sha256']
    for e in b['objects']:assert sha(cold.REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    original=json.loads((PARENT/(opt+'-result.json')).read_text());capsule=Path(original['folder'])/'checkpoint.bin'
    smaller=json.loads((RETRY/(opt+'-result.json')).read_text())
    index=1
    while (RAW/f'{opt}-run{index:03d}').exists():index+=1
    folder=RAW/f'{opt}-run{index:03d}';folder.mkdir();runs=[]
    for mode in ('write','read'):
        dest=folder/mode;dest.mkdir()
        target=capsule if mode=='write' else folder/'write/retry.bin'
        if not target.exists():break
        r=command([b['executable'],PARENT/(opt+'-input.txt'),mode,target,dest],dest);runs.append(r)
        (RAW/(opt+'-progress.json')).write_text(json.dumps(dict(folder=str(folder),runs=runs),indent=2)+'\n')
    assert sha(folder/'write/retry.bin')==smaller['retry_sha256']
    completed=len(runs)==2 and all(r['returncode']==0 for r in runs)
    result=dict(status='TWO_SMALL_COMMITS_COVER_REFUSED_WINDOW_COLD_EXACT' if completed else 'OWN_RETRY_CONTINUATION_REFUSED_REQUIRES_DIAGNOSIS',
        folder=str(folder),runs=runs,executable_sha256=sha(b['executable']),original_checkpoint_sha256=sha(capsule),
        retry_sha256=sha(folder/'write/retry.bin'),work_limit=20000,route_limit_seconds=20,full_macro_goal_achieved=False)
    if completed:
        assert (folder/'write/continued.bin').read_bytes()==(folder/'read/continued.bin').read_bytes()
        result['continued_sha256']=sha(folder/'write/continued.bin')
    for r in runs:
        for before in Path(r['argv'][-1]).glob('step*-before.bin'):
            assert before.read_bytes()==before.with_name(before.name.replace('-before','-after')).read_bytes()
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(opt,result['status'])
    for r in runs:print('\n'.join(l for l in r['stdout'].splitlines() if l.lstrip().startswith(('REFINE_ADMISSION','FMR_SOURCE','FMR_TRIAL'))))


if __name__=='__main__':
    if sys.argv[1]=='generate':PROBE.write_text(generated_probe())
    elif len(sys.argv)==2:build(sys.argv[1])
    else:route(sys.argv[1])
