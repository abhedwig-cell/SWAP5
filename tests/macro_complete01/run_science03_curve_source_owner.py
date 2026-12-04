"""Selected native factored spatial references and original native word ownership."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
RES=json.loads((REPO/'integration/macro-complete01/SCIENCE03_CURRENT_CURVE_RESOURCES.json').read_text())
ROOT=PREVIOUS.parent;RAW=ROOT/'curve-source-owner';RAW.mkdir(exist_ok=True)
def run(opt):
    build=json.loads((ROOT/'pooled-stock-host'/f'{opt}-dependency-build.json').read_text());entries=build['objects']
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-curve-source-owner-{number:03d}';worker.mkdir()
    for e in entries:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+str(worker),'-I'+build['worker'],'-J'+str(worker)]
    r=dict(build=build,folder=str(dest),fresh_objects=[],runs={},compiler_sha256=sha(COMPILER))
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    objects=[]
    for label in ('src/process/macropore/mod_macropore_pooled_contact_path.f90','src/process/macropore/mod_macropore_pooled_geometry_integral.f90',
        'src/process/macropore/mod_macropore_reference_disc.f90','src/process/macropore/mod_macropore_pooled_reference.f90',
        'src/process/macropore/mod_macropore_pooled_birth_chart.f90',
        'src/process/macropore/mod_macropore_reference_endpoint_root.f90','src/process/macropore/mod_macropore_pooled_reference_factored.f90',
        'src/process/macropore/mod_macropore_reference_hyperbolic.f90',
        'src/process/macropore/mod_macropore_pooled_reference_birth_window.f90',
        'src/process/macropore/mod_macropore_pooled_reference_time.f90','src/process/macropore/mod_macropore_material_exchange.f90','src/process/macropore/mod_macropore_material_point_bounds.f90',
        'src/process/macropore/mod_macropore_root_age_density.f90',
        'src/process/macropore/mod_macropore_reversal_kernel.f90','src/process/macropore/mod_macropore_reversal_history.f90',
        'src/process/macropore/mod_macropore_reversal_prefix.f90','src/process/macropore/mod_macropore_current_reference_curve.f90',
        'src/process/macropore/mod_macropore_pooled_point_source.f90','tests/macro_complete01/science03_curve_source_owner_probe.f90'):
        p=REPO/label;s=worker/p.name;s.write_bytes(p.read_bytes());obj=worker/(p.stem+'.o');cr=command([COMPILER,*flags,'-c',s,'-o',obj],worker)
        row=dict(source=str(s),source_sha256=sha(s),original_source=label,compile=cr);r['fresh_objects'].append(row);persist();assert cr['returncode']==0,cr
        row.update(object=str(obj),object_sha256=sha(obj),modules={str(p):sha(p) for p in [*worker.glob('*.mod'),*worker.glob('*.smod')]});objects.append(obj)
    exe=worker/'factored.exe';rsp=worker/'link.rsp'
    rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*[e['object'] for e in entries[:-1]],*objects,'-o',exe])+'\n')
    r['link']=command([COMPILER,'@'+str(rsp)],worker);persist();assert r['link']['returncode']==0,r['link']
    r.update(executable=str(exe),executable_sha256=sha(exe),link_response=str(rsp),link_response_sha256=sha(rsp))
    owner=json.loads((ROOT/'pooled-reference-publication'/f'{opt}-result.json').read_text());capsule=Path(owner['input'])
    assert sha(capsule)==owner['input_sha256'];r.update(input=str(capsule),input_sha256=sha(capsule))
    for label,mode,cap,query in (('points','points',20000,'.5'),('darcy','darcy',20000,'.5'),('guards','guards',20000,'.5')):
        out=dest/label;out.mkdir();trial=command([exe,capsule,query,str(cap),'1','256',mode],out);r['runs'][label]=trial;persist()
        assert trial['returncode']==0 and trial['seconds']<20,trial
        assert (out/'own-component.bin').read_bytes()==capsule.read_bytes()
        print(opt,label,trial['stdout'],flush=True)
    import re
    prep=int(re.search(r'PREP\s+1\s+(\d+)',r['runs']['points']['stdout'])[1])
    first=int(re.search(r'FIRST\s+1\s+\d+\s+(\d+)',r['runs']['points']['stdout'])[1])
    r.update(preparation_work=prep,first_query_total=first)
    for label,mode,cap in (('prepare-budget','init-budget',prep-1),('query-budget','budget',first-1)):
        out=dest/label;out.mkdir();trial=command([exe,capsule,'.5',str(cap),'1','256',mode],out);r['runs'][label]=trial;persist()
        assert trial['returncode']==0 and trial['seconds']<20,trial
        assert (out/'own-component.bin').read_bytes()==capsule.read_bytes()
        print(opt,label,trial['stdout'],flush=True)
    cold=dest/'cold';cold.mkdir();r['cold']=command([exe,dest/'points/own-component.bin','.5','20000','1','256','points'],cold);persist()
    assert r['cold']['returncode']==0 and r['cold']['stdout']==r['runs']['points']['stdout'] and r['cold']['seconds']<20,r['cold']
    assert (cold/'own-component.bin').read_bytes()==capsule.read_bytes()
    r.update(production_dispatch_changed=False,current198_runtime_integration=False,original_periods_launched=0,full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/f'{opt}-result.json'):p.write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':run(sys.argv[1])
