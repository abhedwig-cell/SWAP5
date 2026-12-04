"""Selected native factored spatial references and original native word ownership."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-reference-time';RAW.mkdir(exist_ok=True)
def run(opt):
    build=json.loads((ROOT/'pooled-stock-host'/f'{opt}-dependency-build.json').read_text());entries=build['objects']
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-pooled-reference-time-{number:03d}';worker.mkdir()
    for e in entries:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+build['worker'],'-I'+str(worker),'-J'+str(worker)]
    r=dict(build=build,folder=str(dest),fresh_objects=[],runs={},compiler_sha256=sha(COMPILER))
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    objects=[]
    for label in ('src/process/macropore/mod_macropore_pooled_contact_path.f90','src/process/macropore/mod_macropore_pooled_geometry_integral.f90',
        'src/process/macropore/mod_macropore_reference_disc.f90','src/process/macropore/mod_macropore_pooled_reference.f90',
        'src/process/macropore/mod_macropore_reference_endpoint_root.f90','src/process/macropore/mod_macropore_pooled_reference_factored.f90',
        'src/process/macropore/mod_macropore_pooled_reference_time.f90','tests/macro_complete01/science03_pooled_reference_time_probe.f90'):
        p=REPO/label;s=worker/p.name;s.write_bytes(p.read_bytes());obj=worker/(p.stem+'.o');cr=command([COMPILER,*flags,'-c',s,'-o',obj],worker)
        row=dict(source=str(s),source_sha256=sha(s),original_source=label,compile=cr);r['fresh_objects'].append(row);persist();assert cr['returncode']==0,cr
        row.update(object=str(obj),object_sha256=sha(obj),modules={str(p):sha(p) for p in [*worker.glob('*.mod'),*worker.glob('*.smod')]});objects.append(obj)
    exe=worker/'factored.exe';rsp=worker/'link.rsp'
    rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*[e['object'] for e in entries[:-1]],*objects,'-o',exe])+'\n')
    r['link']=command([COMPILER,'@'+str(rsp)],worker);persist();assert r['link']['returncode']==0,r['link']
    r.update(executable=str(exe),executable_sha256=sha(exe),link_response=str(rsp),link_response_sha256=sha(rsp))
    owner=json.loads((ROOT/'pooled-reference-publication'/f'{opt}-result.json').read_text());capsule=Path(owner['input'])
    assert sha(capsule)==owner['input_sha256'];r.update(input=str(capsule),input_sha256=sha(capsule))
    out=dest/'warm';out.mkdir();r['trial']=command([exe,capsule,'0'],out);persist()
    assert r['trial']['returncode']==0 and r['trial']['seconds']<20,r['trial']
    assert (out/'own-component.bin').read_bytes()==capsule.read_bytes()
    cold=dest/'cold';cold.mkdir();r['cold']=command([exe,out/'own-component.bin','0'],cold);persist()
    assert r['cold']['returncode']==0 and r['cold']['stdout']==r['trial']['stdout'] and (cold/'own-component.bin').read_bytes()==capsule.read_bytes(),r['cold']
    refused=dest/'late-refusal';refused.mkdir();r['late_refusal']=command([exe,capsule,'0','18948'],refused);persist()
    assert r['late_refusal']['returncode']==0 and (refused/'own-component.bin').read_bytes()==capsule.read_bytes(),r['late_refusal']
    retry=refused/'retry';retry.mkdir();r['retry']=command([exe,refused/'own-component.bin','0'],retry);persist()
    assert r['retry']['returncode']==0 and r['retry']['stdout']==r['trial']['stdout'] and (retry/'own-component.bin').read_bytes()==capsule.read_bytes(),r['retry']
    out=dest/'controls';out.mkdir();r['controls']=command([exe,capsule,'0','20000','1','256','controls'],out);persist()
    assert r['controls']['returncode']==0 and r['controls']['seconds']<20 and (out/'own-component.bin').read_bytes()==capsule.read_bytes(),r['controls']
    r.update(production_changed=False,current198_runtime_integration=False,original_model_periods_launched=0,full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/f'{opt}-result.json'):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,r['trial']['stdout'])
if __name__=='__main__':run(sys.argv[1])
