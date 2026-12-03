"""Read-only actual temporal indicator at the retained phase refusal/retry."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
RAW=PREVIOUS.parent/'locator-integrated19'
def run(opt):
    root=RAW/'phase-retry';b=json.loads((root/(opt+'-build.json')).read_text());old=json.loads((root/(opt+'-result.json')).read_text())
    label='src/transaction/mod_transaction_reference.f90';e=next(e for e in b['objects'] if e['source']==label)
    for z in b['objects']:
        assert sha(REPO/z['source'])==z['source_sha256'] and sha(z['object'])==z['object_sha256']
        for path,digest in z['modules'].items():assert sha(path)==digest
    folder=Path(RES[opt]['path'])/'worker-science03-locator-temporal';folder.mkdir(exist_ok=True)
    source=folder/Path(label).name;text=(REPO/label).read_text();marker='      result%temporal_error = terr';assert text.count(marker)==1
    source.write_text(text.replace(marker,"      write(0,*)'INTEGRATED_ACTUAL_TEMPORAL ',t0,attempt_dt,terr,policy%temporal_tolerance\n"+marker))
    obj=folder/'temporal.o';flags=[f for f in e['flags'] if not f.startswith('-J')]+['-J'+str(folder)]
    compile_result=command([COMPILER,*flags,'-c',source,'-o',obj],folder);assert compile_result['returncode']==0,compile_result
    for path,digest in e['modules'].items():assert sha(folder/Path(path).name)==digest
    exe=folder/'phase.exe';link=command([COMPILER,'-'+opt,*[obj if z is e else z['object'] for z in b['objects']],'-o',exe],folder);assert link['returncode']==0,link
    dest=RAW/(opt+'-phase-temporal');dest.mkdir();runs=[]
    for original in old['runs']:
        args=original['argv'];out=dest/args[2];out.mkdir();native=command([exe,*args[1:-1],out],out)
        assert native['returncode']==original['returncode']==0 and native['stdout']==original['stdout']
        for p in Path(args[-1]).glob('*.bin'):assert p.read_bytes()==(out/p.name).read_bytes()
        runs.append(native)
    temporal=[l.split()[1:] for l in runs[0]['stderr'].splitlines() if l.lstrip().startswith('INTEGRATED_ACTUAL_TEMPORAL')]
    assert len(temporal)==2 and float(temporal[0][2])>1e300 and float(temporal[1][2])<=float(temporal[1][3])
    result=dict(source=str(source),source_sha256=sha(source),object=str(obj),object_sha256=sha(obj),compile=compile_result,link=link,executable=str(exe),executable_sha256=sha(exe),public_module_exact=True,reused_objects=b['objects'],runs=runs,temporal=temporal,full_macro_goal_achieved=False)
    (RAW/(opt+'-phase-temporal.json')).write_text(json.dumps(result,indent=2)+'\n');print(opt,'ACTUAL_PHASE_REFUSAL_AND_FINITE_RETRY',temporal)
if __name__=='__main__':run(sys.argv[1])
