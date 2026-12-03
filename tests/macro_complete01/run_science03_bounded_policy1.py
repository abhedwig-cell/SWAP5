"""One original16policy1 control: incumbent versus fresh selected-policy dispatcher."""
import json,os,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'bounded-policy1';RAW.mkdir(exist_ok=True)
def load(p):return json.loads(Path(p).read_text())
def run(opt):
    old=load(ROOT/'refinement128-runtime-reference'/(opt+'-result.json'));new=load(ROOT/'bounded-policy-reference'/(opt+'-result.json'))
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-bounded-policy1-{number:03d}';worker.mkdir()
    r=dict(incumbent=old,new=new,folder=str(dest),programs={},runs={},full_macro_goal_achieved=False)
    text=(REPO/'tests/macro_complete01/science03_two_sided_trajectory20.f90').read_text()
    marker="  call require(source_policy==0.or.source_policy==2,'selected source method only')";assert text.count(marker)==1
    text=text.replace(marker,"  call require(source_policy==1,'selected policy1 control only')")
    inp=ROOT/'incremental-integrated20'/(opt+'-input.txt');os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1';os.environ['SWAP5_DIAG_YOUNG_BOUND']='1'
    for label,record in (('incumbent',old),('selected',new)):
        build=record['build'];entries=build['objects'];ch=sha(COMPILER)
        for e in entries:
            assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
            for p,h in e['modules'].items():assert sha(p)==h
        src=worker/(label+'.f90');src.write_text(text);obj=worker/(label+'.o');exe=worker/(label+'.exe');rsp=worker/(label+'.rsp')
        flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+build['worker'],'-J'+str(worker)]
        cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
        rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*[e['object'] for e in entries[:-1]],obj,'-o',exe])+'\n')
        link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
        program=dict(source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr,
            executable=str(exe),executable_sha256=sha(exe),link=link,link_response=str(rsp),link_response_sha256=sha(rsp))
        r['programs'][label]=program
        checkpoint=dest/(label+'-checkpoint.bin')
        for mode in ('write','read'):
            key=label+'-'+mode;out=dest/key;out.mkdir();trial=command([program['executable'],inp,mode,checkpoint,out,'1','16'],out)
            r['runs'][key]=trial;(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
            assert trial['returncode']==0,trial
            for p in out.glob('step*-before.bin'):assert p.read_bytes()==p.with_name(p.name.replace('-before','-after')).read_bytes()
        for p in (dest/(label+'-read')).glob('*.bin'):assert p.read_bytes()==(dest/(label+'-write')/p.name).read_bytes()
    oldfiles={p.relative_to(dest/'incumbent-write') for p in (dest/'incumbent-write').glob('*.bin')}
    assert oldfiles=={p.relative_to(dest/'selected-write') for p in (dest/'selected-write').glob('*.bin')}
    for name in oldfiles:assert (dest/'incumbent-write'/name).read_bytes()==(dest/'selected-write'/name).read_bytes()
    r.update(all_incumbent_policy1_native_exact=True,native_files=len(oldfiles),final_sha256=sha(dest/'selected-write/final.bin'))
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'POLICY1_INCUMBENT_OWN_COLD_EXACT',r['final_sha256'])
if __name__=='__main__':run(sys.argv[1])
