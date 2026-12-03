"""Qualify opaque current-reference batch on original native endpoint contexts."""
import json,shutil,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;PARENT=ROOT/'past-begin-integrated20';RAW=ROOT/'current-reference-receipt20';RAW.mkdir(exist_ok=True)
def run(opt):
    b=json.loads((ROOT/'current-reference-integrated20'/(opt+'-build.json')).read_text())
    objects=[e for e in b['objects'][:-1] if e['source']!='src/process/macropore/mod_macropore_current_reference_receipt.f90']
    number=1
    while (RAW/f'{opt}-native{number:03d}').exists() or (Path(RES[opt]['path'])/f'worker-science03-current-reference-receipt20-{number:03d}').exists():number+=1
    folder=Path(RES[opt]['path'])/f'worker-science03-current-reference-receipt20-{number:03d}';folder.mkdir(exist_ok=True)
    for e in objects:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest;shutil.copyfile(path,folder/Path(path).name)
    source=REPO/'tests/macro_complete01/science03_current_reference_receipt20.f90';obj=folder/'points.o'
    flags=[f for f in b['objects'][-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(folder),'-J'+str(folder)]
    receipt_source=REPO/'src/process/macropore/mod_macropore_current_reference_receipt.f90';receipt_obj=folder/'receipt.o'
    receipt_compile=command([COMPILER,*flags,'-c',receipt_source,'-o',receipt_obj],folder)
    (RAW/(opt+'-receipt-compile.json')).write_text(json.dumps(receipt_compile,indent=2)+'\n');assert receipt_compile['returncode']==0,receipt_compile
    compile_result=command([COMPILER,*flags,'-c',source,'-o',obj],folder)
    (RAW/(opt+'-compile.json')).write_text(json.dumps(compile_result,indent=2)+'\n');assert compile_result['returncode']==0,compile_result
    exe=folder/'points.exe';link=command([COMPILER,*flags,*[e['object'] for e in objects],receipt_obj,obj,'-o',exe],folder);assert link['returncode']==0,link
    r=json.loads((PARENT/(opt+'-result.json')).read_text());capsule=Path(r['folder'])/'write/step004.bin'
    assert sha(capsule)=='b295c0f2ba79de5ab62e02fa9f7c12ae2170d93863e5f73fbec1de67bb22a48c'
    intervals=[]
    for l in r['runs'][0]['stderr'].splitlines():
        t=l.split()
        if not t or t[0]!='MATERIAL_INTERVAL_DIAGNOSTIC':continue
        v=t[3:]
        if float(v[0])>=1+4*2**-20:intervals.append(v[:16])
    assert len(intervals)==3
    inp=RAW/(opt+'-point-input.txt');inp.write_text('\n'.join(' '.join(t) for t in intervals)+'\n')
    dest=RAW/f'{opt}-native{number:03d}';dest.mkdir();native=command([exe,PARENT/(opt+'-input.txt'),'extract',capsule,dest,inp],dest)
    result=dict(receipt_source=str(receipt_source),receipt_source_sha256=sha(receipt_source),receipt_object=str(receipt_obj),receipt_object_sha256=sha(receipt_obj),receipt_compile=receipt_compile,native=native,compile=compile_result,link=link,source=str(source),source_sha256=sha(source),object=str(obj),object_sha256=sha(obj),executable=str(exe),executable_sha256=sha(exe),reused_objects=objects,input=str(inp),input_sha256=sha(inp),folder=str(dest),source_checkpoint_sha256=sha(capsule),full_macro_goal_achieved=False)
    (dest/'result.json').write_text(json.dumps(result,indent=2)+'\n');(RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n');print(opt,native['returncode'],native['stdout'][-1400:]);assert native['returncode']==0,native
    assert (dest/'owner-roundtrip.bin').read_bytes()==capsule.read_bytes()
if __name__=='__main__':run(sys.argv[1])
