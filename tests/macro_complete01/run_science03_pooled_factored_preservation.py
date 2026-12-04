"""Preserve incumbent atomic publication after optional factored context extension."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-factored-preservation';RAW.mkdir(exist_ok=True)
def run(opt):
    build=json.loads((ROOT/'pooled-stock-host'/f'{opt}-dependency-build.json').read_text());entries=build['objects']
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-pooled-factored-preservation-{number:03d}';worker.mkdir()
    for e in entries:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+build['worker'],'-I'+str(worker),'-J'+str(worker)]
    r=dict(build=build,folder=str(dest),fresh_objects=[],runs={},compiler_sha256=sha(COMPILER))
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    objects=[]
    for label in ('src/process/macropore/mod_macropore_pooled_contact_path.f90','src/process/macropore/mod_macropore_pooled_geometry_integral.f90',
        'src/process/macropore/mod_macropore_reference_disc.f90','src/process/macropore/mod_macropore_pooled_reference.f90',
        'src/process/macropore/mod_macropore_pooled_reference_enclosure.f90','src/process/macropore/mod_macropore_pooled_reference_publication.f90',
        'tests/macro_complete01/science03_pooled_publication_probe.f90'):
        p=REPO/label;s=worker/p.name;s.write_bytes(p.read_bytes());obj=worker/(p.stem+'.o');cr=command([COMPILER,*flags,'-c',s,'-o',obj],worker)
        row=dict(source=str(s),source_sha256=sha(s),original_source=label,compile=cr);r['fresh_objects'].append(row);persist();assert cr['returncode']==0,cr
        row.update(object=str(obj),object_sha256=sha(obj),modules={str(p):sha(p) for p in [*worker.glob('*.mod'),*worker.glob('*.smod')]});objects.append(obj)
    exe=worker/'publication.exe';rsp=worker/'link.rsp'
    rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*[e['object'] for e in entries[:-1]],*objects,'-o',exe])+'\n')
    r['link']=command([COMPILER,'@'+str(rsp)],worker);persist();assert r['link']['returncode']==0,r['link']
    r.update(executable=str(exe),executable_sha256=sha(exe),link_response=str(rsp),link_response_sha256=sha(rsp))
    prior=json.loads((ROOT/'pooled-native-enclosure'/f'{opt}-result.json').read_text());capsule=Path(prior['runs']['calibrated']['input'])
    assert sha(capsule)==prior['runs']['calibrated']['input_sha256'];r.update(input=str(capsule),input_sha256=sha(capsule))
    for label,path,mode in (('warm',capsule,'warm'),('cold',dest/'warm/retry.bin','cold'),('recovery',dest/'warm/rejected-owner.bin','recovery')):
        out=dest/label;out.mkdir();trial=command([exe,path,mode],out);r['runs'][label]=trial;persist()
        assert trial['returncode']==0 and trial['seconds']<20,trial
        print(opt,label,trial['stdout'],flush=True)
    published=dest/'warm/retry.bin'
    for p in (dest/'warm/direct.bin',dest/'warm/idempotent.bin',dest/'cold/cold.bin',dest/'recovery/cold.bin'):assert p.read_bytes()==published.read_bytes()
    assert (dest/'warm/rejected-owner.bin').read_bytes()==capsule.read_bytes()
    r.update(published_sha256=sha(published),production_changed=False,current198_runtime_integration=False,original_model_periods_launched=0,full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/f'{opt}-result.json'):p.write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':run(sys.argv[1])
