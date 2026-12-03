"""Native read-only extraction of exact full-owner input; no physical proposal.
Uses the archived pre-edit ABI and exact existing194 objects for the native decoder.
"""
import hashlib,json,shutil,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
from run_science03_arrival_cold import sealed
RAW=PREVIOUS.parent/'past-darcy-native';RAW.mkdir(exist_ok=True)
PARENT=PREVIOUS.parent/'time-refine19'
def run(opt):
    b=json.loads((PARENT/(opt+'-build.json')).read_text());objects=b['objects'][:-1]
    folder=Path(RES[opt]['path'])/'worker-science03-lower-sign';folder.mkdir(exist_ok=True)
    archived=[]
    for e in objects:
        if sha(REPO/e['source'])!=e['source_sha256']:
            data=sealed('SCIENCE03_GLOBAL_REFINE19_EVIDENCE.zip','source/'+e['source'])
            assert hashlib.sha256(data).hexdigest()==e['source_sha256']
            archived.append(dict(source=e['source'],sha256=e['source_sha256'],archive='SCIENCE03_GLOBAL_REFINE19_EVIDENCE.zip'))
        assert sha(e['object'])==e['object_sha256']
        for path,digest in e.get('modules',{}).items():
            assert sha(path)==digest;shutil.copyfile(path,folder/Path(path).name)
    assert [e['source'] for e in archived]==['src/process/macropore/mod_macropore_arrival_source.f90']
    source=REPO/'tests/macro_complete01/science03_global_prefix_extract.f90';obj=folder/'extract.o'
    flags=[f for f in b['objects'][-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(folder),'-J'+str(folder)]
    compile_result=command([COMPILER,*flags,'-c',source,'-o',obj],folder);assert compile_result['returncode']==0,compile_result
    exe=folder/'extract.exe';link=command([COMPILER,*flags,*[e['object'] for e in objects],obj,'-o',exe],folder);assert link['returncode']==0,link
    r=json.loads((PARENT/(opt+'-result.json')).read_text());capsule=Path(r['folder'])/'write/step003.bin'
    assert sha(capsule)=='1b4fea83d3e82e9688078df4b36dd356e4faaa501b9e617f1e431cc2d1821fba'
    i=1
    while (RAW/f'{opt}-extract{i:03d}').exists():i+=1
    dest=RAW/f'{opt}-extract{i:03d}';dest.mkdir()
    native=command([exe,PARENT/(opt+'-input.txt'),'extract',capsule,dest],dest)
    result=dict(native=native,compile=compile_result,link=link,source=str(source),source_sha256=sha(source),
        object=str(obj),object_sha256=sha(obj),executable=str(exe),executable_sha256=sha(exe),
        reused_objects=objects,archived_source_identity=archived,folder=str(dest),source_checkpoint_sha256=sha(capsule),
        scope='Native full-owner read/write and macro/matrix extraction only; no model proposal or new accepted state format.',full_macro_goal_achieved=False)
    if native['returncode']==0:
        assert (dest/'owner-roundtrip.bin').read_bytes()==capsule.read_bytes()
        result['packets']={p.name:sha(p) for p in dest.glob('*.bin')}
    (RAW/(opt+'-extract.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(opt,native['stdout']);assert native['returncode']==0,native
if __name__=='__main__':run(sys.argv[1])
