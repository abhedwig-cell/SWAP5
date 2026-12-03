"""Actual opaque context API and verbatim helper negative controls, same owner."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'arrival15-policy-guards';RAW.mkdir(exist_ok=True)

def run(opt):
    b=json.loads((ROOT/'arrival15-policy'/(opt+'-dependency-build.json')).read_text());entries=b['objects'];ch=sha(COMPILER)
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for p,h in e['modules'].items():assert sha(p)==h
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-arrival15-policy-guards-{number:03d}';worker.mkdir()
    template=REPO/'tests/macro_complete01/science03_arrival15_policy_guards.f90';helper=REPO/'tests/macro_complete01/science03_arrival15_young_box.inc'
    src=worker/'guards.f90';text=template.read_text();assert text.count('  ! HELPER_INSERT')==1
    src.write_text(text.replace('  ! HELPER_INSERT',helper.read_text()));obj=worker/'guards.o';exe=worker/'guards.exe';rsp=worker/'link.rsp'
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+b['worker'],'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
    r=dict(build=b,folder=str(dest),source=str(src),source_sha256=sha(src),template_sha256=sha(template),verbatim_helper_sha256=sha(helper),compile=cr)
    (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n');assert cr['returncode']==0,cr
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*[e['object'] for e in entries[:-1]],obj,'-o',exe])+'\n')
    link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
    r.update(object=str(obj),object_sha256=sha(obj),link=link,link_response=str(rsp),link_response_sha256=sha(rsp),executable=str(exe),executable_sha256=sha(exe))
    original=json.loads((ROOT/'arrival15-diagnostic'/(opt+'-result.json')).read_text());ls=[l.split() for l in original['trial']['stdout'].splitlines()]
    first=next(l for l in ls if l and l[0]=='ARRIVAL15_SOURCE');clock=next(l for l in ls if l and l[0]=='ARRIVAL15_CLOCK');parts=next(l for l in ls if l and l[0]=='ARRIVAL15_COMPONENTS')
    params=[first[2],first[8],first[7],first[5],first[6],clock[3],clock[6],clock[7],parts[3]]
    p=dest/'helper-input.txt';p.write_text(' '.join(params)+'\n')
    inp=ROOT/'incremental-integrated20'/(opt+'-input.txt');owner=Path(original['folder'])/'captured.macro.bin'
    trial=command([exe,inp,owner,p],dest);r['trial']=trial
    (dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n');assert trial['returncode']==0,trial
    r.update(input_sha256=sha(inp),owner_sha256=sha(owner),helper_input_sha256=sha(p))
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,trial['stdout'],flush=True)

if __name__=='__main__':run(sys.argv[1])
