"""One actual26 attempt using freshly compiled private opaque-prefix ABI."""
import json,os,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'clock-prefix-probe';RAW.mkdir(exist_ok=True)
CACHE=ROOT/'clock-prefix-private'
def load(p):return json.loads(Path(p).read_text())
def run(opt):
    b=load(CACHE/(opt+'-dependency-build.json'));entries=b['objects'];assert b['complete'] and (b.get('fresh_compilations')==198 or b.get('inherited_fresh_source_closure')==198)
    previous=load(ROOT/'clock26-diagnostic'/(opt+'-result.json'));program=previous['replacements'][-1];assert sha(program['source'])==program['source_sha256']
    worker=Path(RES[opt]['path'])/('worker-science03-'+RAW.name);worker.mkdir();dest=RAW/(opt+'-001');dest.mkdir();ch=sha(COMPILER)
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for p,h in e['modules'].items():assert sha(p)==h
    src=worker/'point26.f90';src.write_bytes(Path(program['source']).read_bytes());obj=worker/'point26.o';exe=worker/'point26.exe';rsp=worker/'link.rsp'
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+b['worker'],'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*[e['object'] for e in entries[:-1]],obj,'-o',exe])+'\n')
    link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
    args=previous['trial']['argv'].copy();args[0]=str(exe);args[4]=str(dest)
    r=dict(build=b,folder=str(dest),source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr,link=link,
        link_response=str(rsp),link_response_sha256=sha(rsp),executable=str(exe),executable_sha256=sha(exe),full_macro_goal_achieved=False)
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1';os.environ['SWAP5_DIAG_YOUNG_BOUND']='1';trial=command(args,dest);r['trial']=trial
    (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n');assert trial['returncode']==0,trial
    initial=Path(args[3]);assert initial.read_bytes()==(dest/'step026-before.bin').read_bytes()==(dest/'step026-after.bin').read_bytes()
    r.update(initial_owner_sha256=sha(initial),result_owner_sha256=sha(dest/'result-owner.bin'))
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'PRIVATE_CLOCK_PREFIX26',r['result_owner_sha256'],flush=True)
    print('\n'.join(l for l in trial['stdout'].splitlines() if l.lstrip().startswith(('REFINE_ADMISSION','FMR_SOURCE','FMR_TRIAL'))),flush=True)
if __name__=='__main__':run(sys.argv[1])
