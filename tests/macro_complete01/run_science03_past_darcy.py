"""Native strict support certificate, exact full-proof control and guarded owner."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_saturated_material import build as component_build
RAW=PREVIOUS.parent/'past-darcy-native';RAW.mkdir(exist_ok=True)
def build(opt):component_build(opt,'science03_past_darcy_probe.f90','worker-science03-lower-bound',RAW)
def refresh_source(opt):
    p=RAW/(opt+'-build.json');b=json.loads(p.read_text());relative='src/process/macropore/mod_macropore_arrival_source.f90'
    for e in b['objects']:
        if e['source']!=relative:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    folder=Path(b['executable']).parent/'source-refresh';folder.mkdir(exist_ok=True)
    flags=[f for f in b['flags'] if not f.startswith('-J')]+['-J'+str(folder)]
    obj=folder/'arrival.o';recipe=command([COMPILER,*flags,'-c',REPO/relative,'-o',obj],folder);assert recipe['returncode']==0,recipe
    assert sha(folder/'mod_macropore_arrival_source.mod')==b['modules']['mod_macropore_arrival_source.mod']
    e=next(e for e in b['objects'] if e['source']==relative)
    e.update(source_sha256=sha(REPO/relative),object=str(obj),object_sha256=sha(obj),recipe=recipe)
    exe=Path(b['executable']);link=command([COMPILER,*b['flags'],*[e['object'] for e in b['objects']],'-o',exe],exe.parent)
    assert link['returncode']==0,link
    b.update(link=link,executable_sha256=sha(exe),source_refresh_public_module_exact=True)
    p.write_text(json.dumps(b,indent=2)+'\n')
def route(opt,full=False,legacy=False):
    b=json.loads((RAW/(opt+'-build.json')).read_text());assert sha(b['executable'])==b['executable_sha256']
    if full:
        control=json.loads((RAW/(opt+('-legacy' if legacy else '-full')+'-build.json')).read_text());exe=control['executable'];assert sha(exe)==control['executable_sha256']
    else:exe=b['executable']
    capture=json.loads((RAW/(opt+'-extract.json')).read_text())
    native=command([exe,PREVIOUS.parent/'time-refine19'/(opt+'-input.txt'),RAW,capture['folder'],'full' if full else 'pruned'],RAW)
    result=dict(native=native,executable_sha256=sha(exe),source_checkpoint_sha256=capture['source_checkpoint_sha256'],full_macro_goal_achieved=False)
    (RAW/(opt+('-legacy' if legacy else ('-full' if full else ''))+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(native['stdout']);assert native['returncode']==0,native
    assert [int(l.split()[1]) for l in native['stdout'].splitlines() if l.lstrip().startswith('DARCY_BINDING_REFUSED')]==list(range(1,19))
def full_build(opt,legacy=False):
    b=json.loads((RAW/(opt+'-build.json')).read_text());root=Path(b['executable']).parent/('legacy-no-plan-control' if legacy else 'full-proof-control');root.mkdir(exist_ok=True)
    flags=[f for f in b['flags'] if not f.startswith('-J')]+['-J'+str(root)]
    source=REPO/'src/process/macropore/mod_macropore_arrival_source.f90';text=source.read_text();marker='            if(context%past_slope_ready)then'
    assert text.count(marker)==1;text=text.replace(marker,'            if(.false.)then')
    if legacy:
        call='    call prepare_birth_derivative_plan(local,report,limit)\n'
        assert text.count(call)==1;text=text.replace(call,'')
    private=root/source.name;private.write_text(text);obj=root/'full.o'
    compile_result=command([COMPILER,*flags,'-c',private,'-o',obj],root);assert compile_result['returncode']==0,compile_result
    assert sha(root/'mod_macropore_arrival_source.mod')==b['modules']['mod_macropore_arrival_source.mod']
    objects=[str(obj) if e['source']==source.relative_to(REPO).as_posix() else e['object'] for e in b['objects']]
    exe=root/'full.exe';link=command([COMPILER,*flags,*objects,'-o',exe],root);assert link['returncode']==0,link
    r=dict(source=str(private),source_sha256=sha(private),object=str(obj),object_sha256=sha(obj),compile=compile_result,link=link,
        executable=str(exe),executable_sha256=sha(exe),public_module_exact=True)
    (RAW/(opt+('-legacy' if legacy else '-full')+'-build.json')).write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':
    if len(sys.argv)==2:build(sys.argv[1])
    elif sys.argv[2]=='refresh-source':refresh_source(sys.argv[1])
    elif sys.argv[2] in ('full-build','legacy-build'):full_build(sys.argv[1],sys.argv[2]=='legacy-build')
    else:route(sys.argv[1],sys.argv[2] in ('full','legacy'),sys.argv[2]=='legacy')
