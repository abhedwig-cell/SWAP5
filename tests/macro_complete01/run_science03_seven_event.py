"""Read exact private seven-grown owner; native fresh event plus unchanged real128 oracle."""
import json,shutil,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'seven-event';RAW.mkdir(exist_ok=True)
def load(p):return json.loads(Path(p).read_text())
def run(opt):
    b=load(ROOT/'past-darcy-native'/(opt+'-build.json'));candidate=load(ROOT/'past-darcy-coupled19'/(opt+'-adjacent-receipt-diagnostic.json'))
    capture=load(ROOT/'past-darcy-coupled19'/(opt+'-adjacent-receipt-diagnostic-capture.json'))
    original=Path(candidate['folder']);captured=Path(capture['folder'])
    assert candidate['native']['stdout']==capture['native']['stdout']
    for p in original.rglob('*.bin'):assert p.read_bytes()==(captured/p.relative_to(original)).read_bytes()
    for name in ('private-half-macro.bin','private-half-matrix.bin'):assert (captured/name).read_bytes()==(captured/'read'/name).read_bytes()
    folder=Path(RES[opt]['path'])/'worker-science03-seven-event';folder.mkdir(exist_ok=True)
    objects=b['objects'][:-1]
    for e in objects:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    oldloc='src/runtime/mod_macropore_arrival_location.f90'
    for name,digest in b['modules'].items():
        module=Path(b['executable']).parent/name;assert sha(module)==digest;shutil.copyfile(module,folder/name)
    assert sha(candidate['object'])==candidate['object_sha256']
    source=REPO/'tests/macro_complete01/science03_seven_event_probe.f90';obj=folder/'probe.o'
    flags=[f for f in b['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(folder),'-J'+str(folder)]
    compile_result=command([COMPILER,*flags,'-c',source,'-o',obj],folder);assert compile_result['returncode']==0,compile_result
    exe=folder/'probe.exe';link=command([COMPILER,*flags,*[candidate['object'] if e['source']==oldloc else e['object'] for e in objects],obj,'-o',exe],folder);assert link['returncode']==0,link
    inp=ROOT/'past-darcy-coupled19'/(opt+'-input.txt')
    native=command([exe,inp,RAW,captured],RAW)
    data=dict(native=native,compile=compile_result,link=link,source=str(source),source_sha256=sha(source),object=str(obj),object_sha256=sha(obj),executable=str(exe),executable_sha256=sha(exe),reused_objects=objects,locator=candidate,capture=capture,input=str(inp),input_sha256=sha(inp),full_macro_goal_achieved=False)
    (RAW/(opt+'-native.json')).write_text(json.dumps(data,indent=2)+'\n');assert native['returncode']==0,native
    lines=[x.split() for x in native['stdout'].splitlines()];frames=[x[1:] for x in lines if x[0]=='SEVEN_EVENT_FRAME'];assert len(frames)==9,len(frames)
    state=next(x[1:] for x in lines if x[0]=='FIVE_EVENT_STATE');day=state[1];wet=frames[-1][-1]
    template=(ROOT/'grown-source'/(opt+'-case5-oracle-input.txt')).read_text().splitlines();header=template[1].split();header[0]=day
    rows=['1 9 8 0',' '.join(header),template[2],*template[3:11]]
    for f in frames:rows.extend([' '.join(f[:4]),' '.join(f[4:])])
    rows.extend([' '.join(['0',wet,'1','1.5',repr(.33),'0','0','0','0','0','0',repr(float(day)-float(frames[-1][0]))]),*template[18:]])
    path=RAW/(opt+'-oracle-input.txt');path.write_text('\n'.join(rows)+'\n')
    prior=load(ROOT/'lower-bound-source'/(opt+'-polynomial-result.json'));assert sha(prior['executable'])==prior['executable_sha256']
    oracle=command([prior['executable'],path],RAW)
    result=dict(native=oracle,input=str(path),input_sha256=sha(path),executable=prior['executable'],executable_sha256=prior['executable_sha256'],oracle_source_sha256=prior['source_sha256'],frames=frames,full_macro_goal_achieved=False)
    (RAW/(opt+'-oracle.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(opt,'native',native['returncode'],'oracle',oracle['returncode']);print(oracle['stdout'][-1800:]);print(oracle['stderr'][:500])
if __name__=='__main__':run(sys.argv[1])
