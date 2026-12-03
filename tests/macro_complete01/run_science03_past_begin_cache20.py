"""Read exact full finer owner; qualify prefix reference invariance on native-built tails."""
import json,shutil,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
PARENT=PREVIOUS.parent/'time-refine20';RAW=PREVIOUS.parent/'past-begin-cache20';RAW.mkdir(exist_ok=True)
def run(opt):
    b=json.loads((PARENT/(opt+'-build.json')).read_text());objects=b['objects'][:-1]
    number=1
    while (RAW/f'{opt}-native{number:03d}').exists():number+=1
    folder=Path(RES[opt]['path'])/f'worker-science03-past-begin-cache20-{number:03d}';folder.mkdir(exist_ok=True)
    for e in objects:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest;shutil.copyfile(path,folder/Path(path).name)
    source=REPO/'tests/macro_complete01/science03_past_begin_cache20.f90';obj=folder/'contract.o'
    flags=[f for f in b['objects'][-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(folder),'-J'+str(folder)]
    cache_source=REPO/'src/process/macropore/mod_macropore_past_begin_cache.f90';cache_obj=folder/'cache.o'
    cache_compile=command([COMPILER,*flags,'-c',cache_source,'-o',cache_obj],folder)
    assert cache_compile['returncode']==0,cache_compile
    compile_result=command([COMPILER,*flags,'-c',source,'-o',obj],folder)
    (RAW/(opt+'-compile.json')).write_text(json.dumps(compile_result,indent=2)+'\n');assert compile_result['returncode']==0,compile_result
    exe=folder/'contract.exe';link=command([COMPILER,*flags,*[e['object'] for e in objects],cache_obj,obj,'-o',exe],folder);assert link['returncode']==0,link
    r=json.loads((PARENT/(opt+'-result.json')).read_text());capsule=Path(r['folder'])/'write/step004.bin'
    assert sha(capsule)=='b295c0f2ba79de5ab62e02fa9f7c12ae2170d93863e5f73fbec1de67bb22a48c'
    dest=RAW/f'{opt}-native{number:03d}';dest.mkdir();native=command([exe,PARENT/(opt+'-input.txt'),'extract',capsule,dest],dest)
    result=dict(native=native,compile=compile_result,link=link,source=str(source),source_sha256=sha(source),object=str(obj),object_sha256=sha(obj),executable=str(exe),executable_sha256=sha(exe),reused_objects=objects,cache_source=str(cache_source),cache_source_sha256=sha(cache_source),cache_object=str(cache_obj),cache_object_sha256=sha(cache_obj),cache_compile=cache_compile,folder=str(dest),source_checkpoint_sha256=sha(capsule),full_macro_goal_achieved=False)
    (dest/'result.json').write_text(json.dumps(result,indent=2)+'\n');(RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n');print(opt,native['returncode'],native['stdout'][-750:]);assert native['returncode']==0,native
    assert (dest/'owner-roundtrip.bin').read_bytes()==capsule.read_bytes()
if __name__=='__main__':run(sys.argv[1])
