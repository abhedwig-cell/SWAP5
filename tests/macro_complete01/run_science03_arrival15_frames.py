"""Decode the literal captured native owner, no scientific source query."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
ROOT=PREVIOUS.parent;RAW=ROOT/'arrival15-diagnostic'

def run(opt):
    b=json.loads((ROOT/'young14-runtime'/(opt+'-dependency-build.json')).read_text());entries=b['objects'];worker=Path(b['worker'])
    ch=sha(COMPILER)
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and ch==e['compiler_sha256']
        for p,h in e['modules'].items():assert sha(p)==h
    src=REPO/'tests/macro_complete01/science03_arrival15_frames.f90';obj=worker/'arrival15-frames.o';exe=worker/'arrival15-frames.exe';rsp=worker/'arrival15-frames.rsp'
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-J'+str(worker)]
    cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker);assert cr['returncode']==0,cr
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*[e['object'] for e in entries[:-1]],obj,'-o',exe])+'\n')
    link=command([COMPILER,'@'+str(rsp)],worker);assert link['returncode']==0,link
    inp=RAW/(opt+'-001/captured.macro.bin');trial=command([exe,inp],RAW);assert trial['returncode']==0,trial
    r=dict(build=b,source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),compile=cr,link=link,link_response=str(rsp),link_response_sha256=sha(rsp),
        executable=str(exe),executable_sha256=sha(exe),input_sha256=sha(inp),trial=trial)
    (RAW/(opt+'-frames.json')).write_text(json.dumps(r,indent=2)+'\n');print(opt,'ACTUAL_NATIVE_FRAMES_ROUNDTRIP_EXACT')

if __name__=='__main__':run(sys.argv[1])
