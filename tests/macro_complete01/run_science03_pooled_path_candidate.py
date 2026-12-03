"""Bind the pooled-path distinction to the actual current native candidate builder."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
from run_science03_pooled_contact_path import selected_inputs
RAW=PREVIOUS.parent/'pooled-path-candidate';RAW.mkdir(exist_ok=True)

def run(opt):
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-pooled-path-candidate-{number:03d}';worker.mkdir()
    baseline=json.loads((PREVIOUS.parent/'arrival-group-runtime'/(opt+'-dependency-build.json')).read_text());entries=baseline['objects']
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256'] and sha(COMPILER)==e['compiler_sha256']
        for path,h in e['modules'].items():assert sha(path)==h
    _,identities,accepted,_,_=selected_inputs();capsule=dest/'accepted-geometry.bin';capsule.write_bytes(accepted)
    inp=PREVIOUS.parent/'incremental-integrated20'/(opt+'-input.txt');fixture=dest/'source-rule.txt';fixture.write_bytes(inp.read_bytes())
    original=json.loads((PREVIOUS.parent/'arrival-group-runtime-reference'/(opt+'-result.json')).read_text());assert sha(fixture)==original['input_sha256']
    src=REPO/'tests/macro_complete01/science03_pooled_path_candidate_probe.f90';module=REPO/'src/process/macropore/mod_macropore_pooled_contact_path.f90'
    for p in (module,src):(dest/('before-'+p.name)).write_bytes(p.read_bytes())
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+baseline['worker'],'-I'+str(worker),'-J'+str(worker)]
    r=dict(folder=str(dest),build=baseline,source=str(src),source_sha256=sha(src),module_source=str(module),module_source_sha256=sha(module),
        input_identities=identities,input=str(fixture),input_sha256=sha(fixture),native_input=str(capsule),native_input_sha256=sha(capsule),compile=[])
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    objects=[]
    for p in (module,src):
        obj=worker/(p.stem+'.o');cr=command([COMPILER,*flags,'-c',p,'-o',obj],worker)
        r['compile'].append(dict(source=str(p),source_sha256=sha(p),trial=cr));persist();assert cr['returncode']==0,cr;objects.append(obj)
    exe=worker/'witness.exe';rsp=worker/'link.rsp'
    rsp.write_text('\n'.join('"'+str(a).replace('\\','/')+'"' for a in [*flags,*[e['object'] for e in entries[:-1]],*objects,'-o',exe])+'\n')
    r['link']=command([COMPILER,'@'+str(rsp)],worker);persist();assert r['link']['returncode']==0,r['link']
    r.update(executable=str(exe),executable_sha256=sha(exe),link_response=str(rsp),link_response_sha256=sha(rsp),
        fresh_objects=[dict(object=str(p),object_sha256=sha(p)) for p in objects],modules={str(p):sha(p) for p in worker.glob('*.mod')})
    r['trial']=command([exe,fixture,capsule],dest);persist();assert r['trial']['returncode']==0,r['trial']
    assert r['trial']['seconds']<20 and 'POOLED_WITNESS_PASS' in r['trial']['stdout']
    r.update(scope='Actual current candidate builder, source-derived two-domain/two-cell closure geometry, declared constant-matrix alpha1 source limit. No full model or GROW admission. Existing dynamic-geometry guard remains.',model_period_invocations=0,production_default_changed=False,full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'ACTUAL_NATIVE_CANDIDATE_POOLED_PATH_DISTINCTION_PASS',r['trial']['seconds'])

if __name__=='__main__':run(sys.argv[1])
