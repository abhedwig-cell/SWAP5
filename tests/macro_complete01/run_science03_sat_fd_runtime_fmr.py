"""One original S7host commit, own continuation and complete native cold file."""
import json,os,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'sat-fd-runtime';RAW.mkdir(exist_ok=True)

def run(opt):
    b=json.loads((RAW/(opt+'-dependency-build.json')).read_text());assert b['complete']
    entries=b['objects'];worker=Path(next(e['object'] for e in entries if e['source'].endswith('mod_macropore_pooled_material_provider.f90'))).parent
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
        assert sha(COMPILER)==e['compiler_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest
    exe=worker/'runtime-fmr.exe';rsp=worker/'fmr-link.rsp'
    arguments=['-'+opt,*[e['object'] for e in entries],'-o',exe]
    rsp.write_text('\n'.join(chr(34)+str(a).replace('\\','/')+chr(34) for a in arguments)+'\n')
    link=command([COMPILER,'@'+str(rsp)],worker)
    assert link['returncode']==0,link
    number=1
    while (RAW/f'{opt}-native{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-native{number:03d}';dest.mkdir()
    anchor=json.loads((PREVIOUS.parent/'incremental-integrated20'/(opt+'-result.json')).read_text())
    capsule=Path(anchor['folder'])/'write/step007.bin'
    assert sha(capsule)=='7cd473420b437d35a402bb39a531846f3f33566d095961634954e64ce886042d'
    inp=PREVIOUS.parent/'incremental-integrated20'/(opt+'-input.txt')
    os.environ['SWAP5_DIAG_MATERIAL_EVENTS']='1';runs={}
    for mode in ('original','write','read'):
        out=dest/mode;out.mkdir()
        native_input=dest/'write/checkpoint.bin' if mode=='read' else capsule
        native=command([exe,inp,mode,native_input,out],out)
        runs[mode]=native
        (dest/'partial-result.json').write_text(json.dumps(dict(runs=runs),indent=2)+'\n')
        assert native['returncode']==0,native
        for before in out.glob('step*-before.bin'):assert before.read_bytes()==before.with_name(before.name.replace('-before','-after')).read_bytes()
    assert (dest/'write/direct.bin').read_bytes()==(dest/'read/cold.bin').read_bytes()
    r=dict(build=b,link=link,executable=str(exe),executable_sha256=sha(exe),source_checkpoint_sha256=sha(capsule),
        input_sha256=sha(inp),runs=runs,folder=str(dest),checkpoint_sha256=sha(dest/'write/checkpoint.bin'),
        direct_sha256=sha(dest/'write/direct.bin'),cold_sha256=sha(dest/'read/cold.bin'),full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    for mode,rn in runs.items():
        print(opt,mode, '\n'.join(l for l in rn['stdout'].splitlines() if l.lstrip().startswith(('REFINE_ADMISSION','FMR_SOURCE','FMR_TRIAL','TWO_SIDED_','FMR_MACRO_FREE_CONTROL_PASS'))),flush=True)

if __name__=='__main__':run(sys.argv[1])
