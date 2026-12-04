"""Selected native factored spatial references and original native word ownership."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-birth-point-source';RAW.mkdir(exist_ok=True)
def run(opt):
    build=json.loads((ROOT/'pooled-stock-host'/f'{opt}-dependency-build.json').read_text());entries=build['objects']
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-pooled-birth-point-source-{number:03d}';worker.mkdir()
    for e in entries:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+build['worker'],'-I'+str(worker),'-J'+str(worker)]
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
        'src/process/macropore/mod_macropore_pooled_point_source.f90','tests/macro_complete01/science03_pooled_birth_point_probe.f90'):
        p=REPO/label;s=worker/p.name;s.write_bytes(p.read_bytes());obj=worker/(p.stem+'.o');cr=command([COMPILER,*flags,'-c',s,'-o',obj],worker)
        row=dict(source=str(s),source_sha256=sha(s),original_source=label,compile=cr);r['fresh_objects'].append(row);persist();assert cr['returncode']==0,cr
        row.update(object=str(obj),object_sha256=sha(obj),modules={str(p):sha(p) for p in [*worker.glob('*.mod'),*worker.glob('*.smod')]});objects.append(obj)
    exe=worker/'factored.exe';rsp=worker/'link.rsp'
    rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*[e['object'] for e in entries[:-1]],*objects,'-o',exe])+'\n')
    r['link']=command([COMPILER,'@'+str(rsp)],worker);persist();assert r['link']['returncode']==0,r['link']
    r.update(executable=str(exe),executable_sha256=sha(exe),link_response=str(rsp),link_response_sha256=sha(rsp))
    owner=json.loads((ROOT/'pooled-reference-publication'/f'{opt}-result.json').read_text());capsule=Path(owner['input'])
    assert sha(capsule)==owner['input_sha256'];r.update(input=str(capsule),input_sha256=sha(capsule))
    for mode in ('phi','darcy','old-material','guards','coordinate','fallback'):
        out=dest/mode;out.mkdir();trial=command([exe,capsule,'0','20000','1','256',mode],out);r['runs'][mode]=trial;persist()
        assert trial['returncode']==0 and trial['seconds']<20,trial
        assert (out/'own-component.bin').read_bytes()==capsule.read_bytes()
        print(opt,mode,trial['stdout'],flush=True)
    cold=dest/'cold';cold.mkdir();r['cold']=command([exe,dest/'phi/own-component.bin','0','20000','1','256','phi'],cold);persist()
    assert r['cold']['returncode']==0 and r['cold']['stdout']==r['runs']['phi']['stdout'] and (cold/'own-component.bin').read_bytes()==capsule.read_bytes(),r['cold']
    late=dest/'late';late.mkdir();r['late']=command([exe,capsule,'0','9066','1','256','phi'],late);persist()
    assert r['late']['returncode']==0 and (late/'own-component.bin').read_bytes()==capsule.read_bytes(),r['late']
    retry=late/'retry';retry.mkdir();r['retry']=command([exe,late/'own-component.bin','0','20000','1','256','phi'],retry);persist()
    assert r['retry']['returncode']==0 and r['retry']['stdout']==r['runs']['phi']['stdout'] and (retry/'own-component.bin').read_bytes()==capsule.read_bytes(),r['retry']
    r.update(production_dispatch_changed=False,current198_runtime_integration=False,original_periods_launched=0,full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/f'{opt}-result.json'):p.write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':run(sys.argv[1])
