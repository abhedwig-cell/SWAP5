"""Selected native factored spatial references and original native word ownership."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
RES=json.loads((REPO/'integration/macro-complete01/SCIENCE03_CURRENT_CURVE_RESOURCES.json').read_text())
ROOT=PREVIOUS.parent;RAW=ROOT/'native-complete-potential';RAW.mkdir(exist_ok=True)
def run(opt):
    build=json.loads((ROOT/'pooled-stock-host'/f'{opt}-dependency-build.json').read_text());entries=build['objects']
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-native-complete-potential-{number:03d}';worker.mkdir()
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
        'src/process/macropore/mod_macropore_pooled_point_source.f90','src/process/macropore/mod_macropore_pooled_potential_partition.f90','tests/macro_complete01/science03_native_potential_probe.f90'):
        p=REPO/label;s=worker/p.name;s.write_bytes(p.read_bytes());obj=worker/(p.stem+'.o');cr=command([COMPILER,*flags,'-c',s,'-o',obj],worker)
        row=dict(source=str(s),source_sha256=sha(s),original_source=label,compile=cr);r['fresh_objects'].append(row);persist();assert cr['returncode']==0,cr
        row.update(object=str(obj),object_sha256=sha(obj),modules={str(p):sha(p) for p in [*worker.glob('*.mod'),*worker.glob('*.smod')]});objects.append(obj)
    exe=worker/'factored.exe';rsp=worker/'link.rsp'
    rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*[e['object'] for e in entries[:-1]],*objects,'-o',exe])+'\n')
    r['link']=command([COMPILER,'@'+str(rsp)],worker);persist();assert r['link']['returncode']==0,r['link']
    r.update(executable=str(exe),executable_sha256=sha(exe),link_response=str(rsp),link_response_sha256=sha(rsp))
    owner=json.loads((ROOT/'pooled-reference-publication'/f'{opt}-result.json').read_text());capsule=Path(owner['input'])
    assert sha(capsule)==owner['input_sha256'];r.update(input=str(capsule),input_sha256=sha(capsule))
    from qualify_science03_pooled_point_source import rows
    def trial(label,cap,mode,input=None):
        out=dest/label;out.mkdir();t=command([exe,input or capsule,'0',str(cap),'1','256',mode],out);r['runs'][label]=t;persist()
        assert t['returncode']==0 and t['seconds']<20,t
        assert (out/'own-component.bin').read_bytes()==capsule.read_bytes()
        print(opt,label,rows(t['stdout'],'POTENTIAL'),rows(t['stdout'],'POTENTIAL_VALUES'),flush=True)
        return t
    full=trial('direct',20000,'direct');trial('guards',20000,'guards')
    assert rows(full['stdout'],'POTENTIAL')[0][-2]=='T'
    total=int(rows(full['stdout'],'POTENTIAL')[0][3]);r['total_work']=total
    trial('late',total-1,'budget');fresh=trial('fresh',20000,'direct',dest/'late/own-component.bin')
    assert full['stdout']==fresh['stdout']
    r.update(production_dispatch_changed=False,current198_runtime_integration=False,original_periods_launched=0,full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/f'{opt}-result.json'):p.write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':run(sys.argv[1])
