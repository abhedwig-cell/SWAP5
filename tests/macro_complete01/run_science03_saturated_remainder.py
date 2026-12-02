"""Three short SAT proposals to the same fixed refinement endpoint, own native restart."""
import json,os,sys
from pathlib import Path
import run_science03_cold_material as cold
from run_science03 import command,sha
from audit_science03_time_refine import inventory
RAW=cold.PREVIOUS.parent/'saturated-remainder';RAW.mkdir(exist_ok=True)
PROBE=Path(__file__).with_name('science03_saturated_remainder_probe.f90')
def build(opt):
    cold.RAW=RAW;cold.PROBE=PROBE;cold.generated_probe=lambda:PROBE.read_text()
    cold.build(opt,'worker-science03-saturated-remainder')
def route(opt):
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1'
    b=json.loads((RAW/(opt+'-build.json')).read_text());assert sha(b['executable'])==b['executable_sha256']
    for e in b['objects']:assert sha(cold.REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    original=json.loads((cold.PREVIOUS.parent/'lower-bound-integrated'/(opt+'-result.json')).read_text())
    capsule=Path(original['folder'])/'write/continued.bin';assert sha(capsule)=='1328af55a6c7a102f3f7c06aa8cadf9b5cd686da5fea2108226fdc3224e82b54'
    i=1
    while (RAW/f'{opt}-run{i:03d}').exists():i+=1
    folder=RAW/f'{opt}-run{i:03d}';folder.mkdir();runs=[]
    for mode in ('write','read'):
        dest=folder/mode;dest.mkdir()
        target=capsule if mode=='write' else folder/'write/sat-prefix.bin'
        if not target.exists():break
        r=command([b['executable'],cold.PREVIOUS.parent/'time-refine18'/(opt+'-input.txt'),mode,target,dest],dest)
        runs.append(r);(RAW/(opt+'-progress.json')).write_text(json.dumps(dict(folder=str(folder),runs=runs),indent=2)+'\n')
    completed=len(runs)==2 and all(r['returncode']==0 for r in runs)
    result=dict(status='SATURATED_REMAINDER_FIXED_ENDPOINT_AND_OWN_RESTART_EXACT' if completed else 'SATURATED_REMAINDER_REFUSED_REQUIRES_DIAGNOSIS',
        folder=str(folder),runs=runs,source_checkpoint_sha256=sha(capsule),executable_sha256=sha(b['executable']),full_macro_goal_achieved=False)
    if completed:
        assert (folder/'write/final.bin').read_bytes()==(folder/'read/final.bin').read_bytes()
        result['final_sha256']=sha(folder/'write/final.bin');result['inventory_records']=inventory(runs)
    for r in runs:
        for before in Path(r['argv'][-1]).glob('step*-before.bin'):
            assert before.read_bytes()==before.with_name(before.name.replace('-before','-after')).read_bytes()
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(opt,result['status'])
    for r in runs:print('\n'.join(l for l in r['stdout'].splitlines() if l.lstrip().startswith(('REFINE_ADMISSION','FMR_SOURCE','FMR_TRIAL','ARRIVAL_FMR_STATE'))))
if __name__=='__main__':
    if len(sys.argv)==2:build(sys.argv[1])
    else:route(sys.argv[1])
