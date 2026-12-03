"""One fixed128proposal refinement, same start/end/rules/limits and owncold."""
import json,os,sys,subprocess
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'refinement128';RAW.mkdir(exist_ok=True)
CACHE=ROOT/'arrival15-runtime'

def run(opt):
    cache=CACHE/(opt+'-dependency-build.json');full=json.loads(cache.read_text())
    b={k:v for k,v in full.items() if k!='prior'};entries=b['objects'];assert b['complete'] and len(entries)==198
    ch=sha(COMPILER)
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for p,h in e['modules'].items():assert sha(p)==h
    worker=Path(RES[opt]['path'])/('worker-science03-'+RAW.name);worker.mkdir()
    dest=RAW/(opt+'-001');dest.mkdir()
    template=REPO/'tests/macro_complete01/science03_two_sided_refine64.f90';text=template.read_text()
    assert text.count("call require(nsteps==64,'selected trajectory only')")==1
    text=text.replace('science03_two_sided_refine64','science03_refinement128').replace("call require(nsteps==64,'selected trajectory only')","call require(nsteps==128,'selected trajectory only')")
    src=worker/'trajectory128.f90';src.write_text(text);obj=worker/'trajectory.o';exe=worker/'trajectory.exe';rsp=worker/'link.rsp'
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+b['worker'],'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*[e['object'] for e in entries[:-1]],obj,'-o',exe])+'\n')
    link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
    r=dict(build=b,dependency_build_path=str(cache),dependency_build_sha256=sha(cache),source=str(src),source_sha256=sha(src),template_sha256=sha(template),
        object=str(obj),object_sha256=sha(obj),compile=cr,link=link,link_response=str(rsp),link_response_sha256=sha(rsp),
        executable=str(exe),executable_sha256=sha(exe),folder=str(dest),runs={},full_macro_goal_achieved=False)
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    inp=ROOT/'incremental-integrated20'/(opt+'-input.txt');checkpoint=dest/'checkpoint.bin'
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1';os.environ['SWAP5_DIAG_YOUNG_BOUND']='1';persist()
    for mode in ('write','read'):
        out=dest/mode;out.mkdir()
        try:trial=command([exe,inp,mode,checkpoint,out,'2','128'],out)
        except subprocess.TimeoutExpired as ex:
            trial=dict(returncode=None,timed_out=True,seconds=20,stdout=(ex.stdout or b'').decode() if isinstance(ex.stdout,bytes) else ex.stdout or '',
                stderr=(ex.stderr or b'').decode() if isinstance(ex.stderr,bytes) else ex.stderr or '')
        r['runs'][mode]=trial;persist()
        for p in out.glob('step*-before.bin'):assert p.read_bytes()==p.with_name(p.name.replace('-before','-after')).read_bytes()
        if trial.get('timed_out'):break
        assert trial['returncode']==0 or ('FMR_MATERIAL_FAIL trial completed' in trial['stdout'] and ' F F F ' in trial['stdout']),trial
        if mode=='write':assert checkpoint.exists()
    if len(r['runs'])==2:
        for p in (dest/'read').glob('*.bin'):assert p.read_bytes()==(dest/'write'/p.name).read_bytes(),p.name
        assert r['runs']['write']['returncode']==r['runs']['read']['returncode']
    r.update(input_sha256=sha(inp),final_sha256=sha(dest/'write/final.bin') if (dest/'write/final.bin').exists() else None,
        own_first_checkpoint_sha256=sha(checkpoint) if checkpoint.exists() else None,
        refused_owner_sha256=sha(dest/'write/refusal-owner.bin') if (dest/'write/refusal-owner.bin').exists() else None)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'SELECTED128_FINAL',r['final_sha256'],'REFUSED_OWNER',r['refused_owner_sha256'],flush=True)
    print('\n'.join(l for l in r['runs']['write']['stdout'].splitlines() if l.lstrip().startswith(('REFINE_ADMISSION','FMR_SOURCE','FMR_TRIAL')))[-1300:],flush=True)

if __name__=='__main__':run(sys.argv[1])
