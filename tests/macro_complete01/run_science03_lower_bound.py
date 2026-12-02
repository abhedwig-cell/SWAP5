"""Focused typed charged lower-source bound with exact private owner and binding controls."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_saturated_material import build as component_build
RAW=PREVIOUS.parent/'lower-bound';RAW.mkdir(exist_ok=True)
def build(opt):component_build(opt,'science03_lower_bound_probe.f90','worker-science03-lower-bound',RAW)
def resume(opt):
    p=RAW/(opt+'-build.json');b=json.loads(p.read_text());assert not b['complete']
    failed=RAW/(opt+'-failed-probe-compile.json')
    if not failed.exists():failed.write_bytes(p.read_bytes())
    entries=b['objects'];e=entries[-1];assert e['recipe']['returncode']!=0
    for item in entries[:-1]:
        assert sha(REPO/item['source'])==item['source_sha256'] and sha(item['object'])==item['object_sha256']
    argv=e['recipe']['argv'];folder=Path(argv[-1]).parent
    recipe=command(argv,folder);assert recipe['returncode']==0,recipe
    e.update(source_sha256=sha(REPO/e['source']),recipe=recipe,object=argv[-1],object_sha256=sha(argv[-1]))
    flags=argv[1:argv.index('-c')];exe=folder/'native.exe'
    link=command([COMPILER,*flags,*[i['object'] for i in entries],'-o',exe],folder);assert link['returncode']==0,link
    b.update(complete=True,flags=flags,compiler_sha256=sha(COMPILER),link=link,executable=str(exe),
        executable_sha256=sha(exe),modules={f.name:sha(f) for f in folder.glob('*.mod')})
    p.write_text(json.dumps(b,indent=2)+'\n')
def route(opt):
    b=json.loads((RAW/(opt+'-build.json')).read_text())
    assert sha(b['executable'])==b['executable_sha256']
    replay=json.loads((PREVIOUS.parent/'lower-sign'/(opt+'-result.json')).read_text())
    capture=json.loads(Path(replay['capture']).read_text())
    native=command([b['executable'],replay['input'],RAW,capture['folder']],RAW)
    result=dict(native=native,executable_sha256=sha(b['executable']),full_macro_goal_achieved=False)
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(native['stdout']);assert native['returncode']==0,native
    refused=[int(l.split()[1]) for l in native['stdout'].splitlines() if l.lstrip().startswith('BOUND_BINDING_REFUSED')]
    assert refused==list(range(1,17))
if __name__=='__main__':
    if len(sys.argv)==2:build(sys.argv[1])
    elif sys.argv[2]=='resume':resume(sys.argv[1])
    else:route(sys.argv[1])
