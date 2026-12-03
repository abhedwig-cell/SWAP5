"""Existing policy1 write/cold-read on fresh opaque-prefix ABI; no incumbent rerun."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'clock-prefix-policy1';RAW.mkdir(exist_ok=True)
CACHE=ROOT/'clock-prefix-private'
def load(p):return json.loads(Path(p).read_text())
def run(opt):
    b=load(CACHE/(opt+'-dependency-build.json'));entries=b['objects'];ch=sha(COMPILER)
    old=load(ROOT/'bounded-policy1'/(opt+'-result.json'))
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-{RAW.name}-{number:03d}';worker.mkdir()
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for p,h in e['modules'].items():assert sha(p)==h
    text=(REPO/'tests/macro_complete01/science03_two_sided_trajectory20.f90').read_text()
    marker="  call require(source_policy==0.or.source_policy==2,'selected source method only')";assert text.count(marker)==1
    text=text.replace(marker,"  call require(source_policy==1,'selected policy1 control only')")
    src=worker/'policy1.f90';src.write_text(text);obj=worker/'policy1.o';exe=worker/'policy1.exe';rsp=worker/'link.rsp'
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+b['worker'],'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*[e['object'] for e in entries[:-1]],obj,'-o',exe])+'\n')
    link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
    r=dict(build=b,folder=str(dest),source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr,link=link,
        executable=str(exe),executable_sha256=sha(exe),link_response=str(rsp),link_response_sha256=sha(rsp),runs={},incumbent=old)
    inp=ROOT/'incremental-integrated20'/(opt+'-input.txt');checkpoint=dest/'checkpoint.bin'
    for mode in ('write','read'):
        out=dest/mode;out.mkdir();trial=command([exe,inp,mode,checkpoint,out,'1','16'],out);r['runs'][mode]=trial
        (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n');assert trial['returncode']==0 and trial['seconds']<20,trial
    finish(r,dest)
def finish(r,dest):
    old=r['incumbent'];count=0
    for mode in ('write','read'):
        baseline=Path(old['folder'])/('selected-'+mode);names={p.name for p in baseline.glob('*.bin')}
        out=dest/mode;assert names=={p.name for p in out.glob('*.bin')}
        for name in names:assert (out/name).read_bytes()==(baseline/name).read_bytes()
        count+=len(names)
    opt=dest.name.split('-')[0]
    r.update(all_incumbent_policy1_native_exact=True,native_files=count,final_sha256=sha(dest/'write/final.bin'),full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'FRESH_OPAQUE_ABI_POLICY1_COLD_EXACT',r['final_sha256'])
if __name__=='__main__':run(sys.argv[1])
