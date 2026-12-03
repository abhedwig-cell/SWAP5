"""Read-only raw slope/root context on the actually regressed accepted coarse route."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
from run_science03_arrival28_slope_contract import shadow
ROOT=PREVIOUS.parent;RAW=ROOT/'arrival-group-coarse-context';RAW.mkdir(exist_ok=True)
LABEL='src/process/macropore/mod_macropore_arrival_source.f90'
def load(p):return json.loads(Path(p).read_text())
def run(opt):
    b=load(ROOT/'clock-prefix-runtime'/(opt+'-dependency-build.json'));entries=b['objects'];old=load(ROOT/'clock-prefix-runtime-reference'/(opt+'-result.json'))
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-arrival-group-coarse-context-{number:03d}';worker.mkdir();ch=sha(COMPILER)
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for p,h in e['modules'].items():assert sha(p)==h
    e=next(e for e in entries if e['source']==LABEL);src=worker/Path(LABEL).name;src.write_text(shadow(),encoding='utf-8');obj=worker/(src.stem+'.o')
    flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+b['worker'],'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
    r=dict(build=b,folder=str(dest),source=str(src),source_sha256=sha(src),compile=cr,reference=old)
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    persist();assert cr['returncode']==0,cr
    modules={str(worker/Path(p).name):h for p,h in e['modules'].items()}
    for p,h in modules.items():assert sha(p)==h
    caller=old['programs']['policy-fmr'];assert sha(caller['object'])==caller['object_sha256'] and sha(caller['source'])==caller['source_sha256']
    exe=worker/'coarse.exe';rsp=worker/'link.rsp'
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*[obj if q['source']==LABEL else q['object'] for q in entries[:-1]],caller['object'],'-o',exe])+'\n')
    lr=command([COMPILER,'@'+str(rsp)],worker);assert lr['returncode']==0,lr
    r.update(object=str(obj),object_sha256=sha(obj),modules=modules,caller=caller,executable=str(exe),executable_sha256=sha(exe),link=lr,link_response=str(rsp),link_response_sha256=sha(rsp))
    args=old['runs']['fmr-write']['argv'].copy();args[0]=str(exe);args[4]=str(dest)
    trial=command(args,dest);r['trial']=trial;persist()
    assert trial['returncode']==0 and trial['stdout']==old['runs']['fmr-write']['stdout'] and trial['seconds']<20,trial
    for p in (Path(old['folder'])/'fmr-write').glob('*.bin'):assert (dest/p.name).read_bytes()==p.read_bytes()
    r.update(public_module_bytes_exact=True,all_prior_stdout_and_native_bytes_exact=True)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'REGRESSED_COARSE_ORIGINAL_CONTEXT_CAPTURED',sum(l.lstrip().startswith('SLOPE28_CONFIG') for l in trial['stderr'].splitlines()))
if __name__=='__main__':run(sys.argv[1])
