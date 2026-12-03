"""One declared half-step retry after the actual eighth-proposal work refusal."""
import json,os,sys
from pathlib import Path
import run_science03_refine_retry as parent
import run_science03_cold_material as cold
from run_science03 import REPO,sha,command
ROOT=cold.PREVIOUS.parent;PARENT=ROOT/'incremental-integrated20';RAW=ROOT/'incremental-integrated20/eighth-retry';RAW.mkdir(exist_ok=True)
PROBE=Path(__file__).with_name('science03_incremental_retry20.f90')
def generated_probe():
    s=parent.generated_probe()
    assert s.count('dt=2d0**(-18)')==1
    s=s.replace('dt=2d0**(-18)','dt=2d0**(-20)').replace('science03_refine_retry_probe','science03_incremental_retry20')
    s=s.replace("time==1d0+dt,'literal accepted refusal start'","time==1d0+7*dt,'literal accepted refusal start'")
    marker="      call require(.not.result%completed.and..not.candidate%ready(),'genuine literal phase refusal')"
    assert s.count(marker)==1
    s=s.replace(marker,marker+"\n      call require(obs%macropore_material_work_used==20001,'genuine original material work refusal')")
    marker="      call write_fmr_macropore_material_restart(trim(output)//'/refusal-owner.bin',column,template,p%parameter_set_id, &"
    assert s.count(marker)==1
    s=s.replace(marker,"      write(stepfile,'(A,\"/refusal-step\",I3.3,\".bin\")')trim(output),j\n"+marker.replace("trim(output)//'/refusal-owner.bin'","trim(stepfile)"))
    marker="    call require(result%status==CANONICAL_STATUS_COMPLETED.and.result%completed,'trial completed')"
    assert s.count(marker)==1
    s=s.replace(marker,"""    if(.not.result%completed)then
      call require(.not.candidate%ready().and.obs%macropore_material_work_used==20001,'half retry real work refusal')
      call get_state(owner,unchanged);call same(before,unchanged,'half retry refusal owner unchanged')
      write(*,*)'HALF_RETRY_REFUSAL_PASS'
      return
    endif
"""+marker)
    s=s.replace(".not.candidate%ready().and.obs%macropore_material_work_used==20001,'half retry real work refusal'", ".not.candidate%ready().and.obs%macropore_material_work_used<=20001,'half retry genuine bounded refusal'")
    return s
def run(opt):
    assert PROBE.read_text()==generated_probe()
    cold.RAW=RAW;cold.PROBE=PROBE;cold.generated_probe=lambda:PROBE.read_text()
    cold.build(opt,'worker-science03-incremental-retry20-001')
    b=json.loads((RAW/(opt+'-build.json')).read_text());previous=json.loads((PARENT/(opt+'-result.json')).read_text())
    capsule=Path(previous['folder'])/'write/step007.bin'
    assert sha(capsule)=='7cd473420b437d35a402bb39a531846f3f33566d095961634954e64ce886042d'
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1'
    dest=RAW/(opt+'-native001');dest.mkdir();runs=[]
    for mode in ('reject-retry','direct'):
        out=dest/mode;out.mkdir();native=command([b['executable'],PARENT/(opt+'-input.txt'),mode,capsule,out],out);runs.append(native)
        (RAW/(opt+'-progress.json')).write_text(json.dumps(dict(runs=runs),indent=2)+'\n')
        for before in out.glob('step*-before.bin'):assert before.read_bytes()==before.with_name(before.name.replace('-before','-after')).read_bytes()
    complete=all(r['returncode']==0 for r in runs)
    half_refused=all('HALF_RETRY_REFUSAL_PASS' in r['stdout'] for r in runs)
    if complete:
        assert (dest/'reject-retry/retry.bin').read_bytes()==(dest/'direct/retry.bin').read_bytes()
        if half_refused:assert (dest/'direct/retry.bin').read_bytes()==capsule.read_bytes()
    result=dict(status=('EIGHTH_WORK_REFUSAL_AND_DIRECT_HALF_REFUSAL_ROLLBACK_EXACT' if half_refused else 'EIGHTH_WORK_REFUSAL_ROLLBACK_AND_DIRECT_HALF_RETRY_EXACT') if complete else 'DECLARED_HALF_RETRY_NOT_COMPLETED',runs=runs,folder=str(dest),source_checkpoint_sha256=sha(capsule),half_retry_accepted=complete and not half_refused,
        retry_sha256=sha(dest/'direct/retry.bin') if complete else None,full_macro_goal_achieved=False)
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n');print(opt,result['status'])
    print('\n'.join(l for r in runs for l in r['stdout'].splitlines() if l.lstrip().startswith(('REFINE_','FMR_SOURCE'))))
if __name__=='__main__':
    if sys.argv[1]=='generate':PROBE.write_text(generated_probe())
    else:run(sys.argv[1])
