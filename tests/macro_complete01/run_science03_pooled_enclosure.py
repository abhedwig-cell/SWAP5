"""Bounded native schema3 analytic spatial enclosure, no host/runtime activation."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-native-enclosure';RAW.mkdir(exist_ok=True)
def run(opt):
    build=json.loads((ROOT/'pooled-stock-host'/f'{opt}-dependency-build.json').read_text());entries=build['objects']
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-pooled-enclosure-{number:03d}';worker.mkdir()
    for e in entries:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+build['worker'],'-I'+str(worker),'-J'+str(worker)]
    r=dict(build=build,folder=str(dest),fresh_objects=[],runs={},compiler_sha256=sha(COMPILER))
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    objects=[]
    for label in ('src/process/macropore/mod_macropore_pooled_contact_path.f90','src/process/macropore/mod_macropore_pooled_geometry_integral.f90',
        'src/process/macropore/mod_macropore_reference_disc.f90','src/process/macropore/mod_macropore_pooled_reference.f90',
        'src/process/macropore/mod_macropore_pooled_reference_enclosure.f90','tests/macro_complete01/science03_pooled_enclosure_probe.f90'):
        source=REPO/label;snapshot=worker/source.name;snapshot.write_bytes(source.read_bytes());obj=worker/(source.stem+'.o')
        cr=command([COMPILER,*flags,'-c',snapshot,'-o',obj],worker)
        e=dict(source=str(snapshot),source_sha256=sha(snapshot),original_source=label,compile=cr)
        r['fresh_objects'].append(e);persist();assert cr['returncode']==0,cr
        e.update(object=str(obj),object_sha256=sha(obj),modules={str(p):sha(p) for p in [*worker.glob('*.mod'),*worker.glob('*.smod')]});objects.append(obj)
    exe=worker/'enclosure.exe';rsp=worker/'link.rsp'
    rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*[e['object'] for e in entries[:-1]],*objects,'-o',exe])+'\n')
    lr=command([COMPILER,'@'+str(rsp)],worker);r['link']=lr;persist();assert lr['returncode']==0,lr
    r.update(executable=str(exe),executable_sha256=sha(exe),link_response=str(rsp),link_response_sha256=sha(rsp))
    native=json.loads((ROOT/'pooled-reference'/f'{opt}-result.json').read_text())
    for mode in ('base','cycle','calibrated'):
        capsule=Path(native['folder'])/(mode+'-8')/'input-state.bin';assert sha(capsule)==native['runs'][mode+'-8']['component_sha256']
        out=dest/mode;out.mkdir();trial=command([exe,capsule,mode],out);r['runs'][mode]=dict(trial=trial,input=str(capsule),input_sha256=sha(capsule));persist()
        assert trial['returncode']==0 and trial['seconds']<20,trial
        cold=out/'cold';cold.mkdir();ctr=command([exe,out/'own-component.bin',mode],cold);r['runs'][mode]['cold']=ctr;persist()
        assert ctr['returncode']==0 and ctr['stdout']==trial['stdout'] and sha(cold/'own-component.bin')==sha(capsule),ctr
        print(opt,mode,trial['stdout'],flush=True)
    capsule=Path(native['folder'])/'calibrated-8/input-state.bin'
    for label,cap,panels in (('work-refusal',1000,256),('panel-refusal',20000,32)):
        out=dest/label;out.mkdir();trial=command([exe,capsule,'calibrated',str(cap),'1',str(panels)],out)
        r['runs'][label]=dict(trial=trial,input=str(capsule),input_sha256=sha(capsule));persist()
        assert trial['returncode']==0 and trial['seconds']<20,trial
        cold=out/'cold';cold.mkdir();ctr=command([exe,out/'own-component.bin','calibrated'],cold)
        r['runs'][label]['cold_after_refusal']=ctr;persist()
        assert ctr['returncode']==0 and ctr['stdout']==r['runs']['calibrated']['trial']['stdout'],ctr
        print(opt,label,trial['stdout'],flush=True)
    out=dest/'zero';out.mkdir();trial=command([exe,capsule,'zero'],out)
    r['runs']['zero']=dict(trial=trial,input=str(capsule),input_sha256=sha(capsule));persist()
    assert trial['returncode']==0,trial
    r.update(runtime_integration=False,production_changed=False,original_model_periods_launched=0,full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/f'{opt}-result.json'):p.write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':run(sys.argv[1])
