"""Private C-bound unit hook leaves all public module bytes exact; raw literal input only."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
from audit_science03_arrival_group_contract import contexts
from run_science03_arrival_group_private import sources
ROOT=PREVIOUS.parent;RAW=ROOT/'arrival-group-unit';RAW.mkdir(exist_ok=True)
LABEL='src/process/macropore/mod_macropore_arrival_source.f90'
def load(p):return json.loads(Path(p).read_text())
def run(opt):
    b=load(ROOT/'arrival-group-private'/(opt+'-dependency-build.json'));entries=b['objects'];e=next(e for e in entries if e['original_source']==LABEL)
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-arrival-group-unit-{number:03d}';worker.mkdir();ch=sha(COMPILER)
    for q in entries:
        assert sha(REPO/q['source'])==q['source_sha256'] and sha(q['object'])==q['object_sha256'] and ch==q['compiler_sha256']
        for p,h in q['modules'].items():assert sha(p)==h
    text=sources();marker='end module mod_macropore_arrival_source';assert text.count(marker)==1
    text=text.replace(marker,(REPO/'tests/macro_complete01/science03_arrival_group_unit.inc').read_text()+'\n'+marker)
    src=worker/Path(LABEL).name;src.write_text(text,encoding='utf-8');obj=worker/(src.stem+'.o')
    flags=[f for f in e['flags'] if not f.startswith(('-I','-J'))]+['-I'+b['worker'],'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
    r=dict(build=b,folder=str(dest),source=str(src),source_sha256=sha(src),compile=cr,cases={})
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2,default=str)+'\n')
    persist();assert cr['returncode']==0,cr
    modules={str(worker/Path(p).name):h for p,h in e['modules'].items()}
    for p,h in modules.items():assert sha(p)==h,'private C unit hook changed public ABI'
    driver=worker/'unit.f90';driver.write_text("program unit\ninterface\nsubroutine test() bind(C,name='science03_group_unit')\nend subroutine\nend interface\ncall test()\nend program\n")
    dobj=worker/'unit.o';exe=worker/'unit.exe';rsp=worker/'link.rsp'
    dc=command([COMPILER,*flags,'-c',driver,'-o',dobj],worker);assert dc['returncode']==0,dc
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*[obj if q['original_source']==LABEL else q['object'] for q in entries[:-1]],dobj,'-o',exe])+'\n')
    lr=command([COMPILER,'@'+str(rsp)],worker);assert lr['returncode']==0,lr
    r.update(object=str(obj),object_sha256=sha(obj),modules=modules,driver=dict(source=str(driver),source_sha256=sha(driver),object=str(dobj),object_sha256=sha(dobj),compile=dc),
        executable=str(exe),executable_sha256=sha(exe),link=lr,link_response=str(rsp),link_response_sha256=sha(rsp))
    original=load(ROOT/'arrival28-slope-contract'/(opt+'-result.json'));coarse=load(ROOT/'arrival-group-coarse-context'/(opt+'-result.json'))
    cases=contexts(original['trial'])+contexts(coarse['trial']);lines=(ROOT/'incremental-integrated20'/(opt+'-input.txt')).read_text().splitlines();nq=int(lines[1])
    for index,c in enumerate(cases):
        cfg=c['config'];ts=c['frames'][0][-1];tr=float(ts)-float(cfg[1]);data=[f'{len(c["frames"])} {nq}',f'{cfg[0]} {ts} {tr!r} {cfg[2]} {cfg[3]} {cfg[4]}',*lines[2:2+nq]]
        for k,f in enumerate(c['frames'],1):
            data.append(' '.join(f[2:-1]))
            data.extend(f'{float(a)!r} {float(age)!r}' for a,age in c['roots'][k])
        inp=dest/f'context{index}.txt';inp.write_text('\n'.join(data)+'\n');r['cases'][str(index)]=dict(input=str(inp),input_sha256=sha(inp),raw_context=c,runs={})
        def invoke(guard,limit,label):
            t=command([exe,inp,str(guard),str(limit)],dest);r['cases'][str(index)]['runs'][label]=t;persist();assert t['returncode']==0 and t['seconds']<20,t
            assert sha(inp)==r['cases'][str(index)]['input_sha256'];return t
        t=invoke(0,20000,'valid');used=int(next(l.split() for l in t['stdout'].splitlines() if l.lstrip().startswith('GROUP_UNIT '))[5])
        for guard in range(1,11):invoke(guard,20000,'guard'+str(guard))
        for limit in (0,1,used-1):invoke(0,limit,'budget'+str(limit))
    r.update(public_module_bytes_exact=True,scope='Reconstructed literal raw helper context only; coefficient normalization is printed and independently checked. No whole-state/caller binding claim.')
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2,default=str)+'\n')
    print(opt,'THREE_LITERAL_HELPER_CONTEXTS_AND_NEGATIVE_BUDGET_CONTROLS_RECORDED')
if __name__=='__main__':run(sys.argv[1])
