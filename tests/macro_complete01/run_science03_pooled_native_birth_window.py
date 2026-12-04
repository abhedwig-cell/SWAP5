"""Selected native factored spatial references and original native word ownership."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-native-birth-window';RAW.mkdir(exist_ok=True)
def run(opt):
    build=json.loads((ROOT/'pooled-stock-host'/f'{opt}-dependency-build.json').read_text());entries=build['objects']
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-pooled-native-birth-window-{number:03d}';worker.mkdir()
    for e in entries:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+build['worker'],'-I'+str(worker),'-J'+str(worker)]
    r=dict(build=build,folder=str(dest),fresh_objects=[],runs={},compiler_sha256=sha(COMPILER))
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    objects=[]
    for label in ('src/process/macropore/mod_macropore_pooled_contact_path.f90','src/process/macropore/mod_macropore_pooled_geometry_integral.f90',
        'src/process/macropore/mod_macropore_reference_disc.f90','src/process/macropore/mod_macropore_pooled_reference.f90',
        'src/process/macropore/mod_macropore_reference_endpoint_root.f90','src/process/macropore/mod_macropore_pooled_reference_factored.f90',
        'src/process/macropore/mod_macropore_reference_hyperbolic.f90',
        'src/process/macropore/mod_macropore_pooled_reference_birth_window.f90',
        'src/process/macropore/mod_macropore_pooled_reference_time.f90','tests/macro_complete01/science03_pooled_birth_window_probe.f90'):
        p=REPO/label;s=worker/p.name;s.write_bytes(p.read_bytes());obj=worker/(p.stem+'.o');cr=command([COMPILER,*flags,'-c',s,'-o',obj],worker)
        row=dict(source=str(s),source_sha256=sha(s),original_source=label,compile=cr);r['fresh_objects'].append(row);persist();assert cr['returncode']==0,cr
        row.update(object=str(obj),object_sha256=sha(obj),modules={str(p):sha(p) for p in [*worker.glob('*.mod'),*worker.glob('*.smod')]});objects.append(obj)
    exe=worker/'factored.exe';rsp=worker/'link.rsp'
    rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*[e['object'] for e in entries[:-1]],*objects,'-o',exe])+'\n')
    r['link']=command([COMPILER,'@'+str(rsp)],worker);persist();assert r['link']['returncode']==0,r['link']
    r.update(executable=str(exe),executable_sha256=sha(exe),link_response=str(rsp),link_response_sha256=sha(rsp))
    owner=json.loads((ROOT/'pooled-reference-publication'/f'{opt}-result.json').read_text());capsule=Path(owner['input'])
    assert sha(capsule)==owner['input_sha256'];r.update(input=str(capsule),input_sha256=sha(capsule))
    for label,height,cap,panels,mode in (('height01','.1',20000,256,'window'),('height02','.2',20000,256,'window'),
        ('absolute','.1',20000,256,'absolute'),('full-window','.1',20000,256,'full-window'),
        ('zero-window','.1',20000,256,'zero-window'),('reverse-window','.1',20000,256,'reverse-window'),
        ('seam-window','.1',20000,256,'seam-window'),('work-refusal','.1',200,256,'window'),('panel-refusal','.1',20000,4,'window'),('missing','.1',20000,256,'missing'),('late-refusal','.1',371,256,'window')):
        out=dest/label;out.mkdir();trial=command([exe,capsule,height,str(cap),'1',str(panels),mode],out);r['runs'][label]=trial;persist()
        assert trial['returncode']==0 and trial['seconds']<20,trial
        assert (out/'own-component.bin').read_bytes()==capsule.read_bytes()
        print(opt,label,trial['stdout'],flush=True)
        if label in ('height01','height02'):
            cold=out/'cold';cold.mkdir();ctr=command([exe,out/'own-component.bin',height],cold)
            r['runs'][label+'-cold']=ctr;persist()
            assert ctr['returncode']==0 and ctr['stdout']==trial['stdout'] and (cold/'own-component.bin').read_bytes()==capsule.read_bytes(),ctr
        if label in ('work-refusal','panel-refusal','late-refusal'):
            retry=out/'retry';retry.mkdir();ctr=command([exe,out/'own-component.bin',height],retry)
            r['runs'][label+'-retry']=ctr;persist()
            assert ctr['returncode']==0 and ctr['stdout']==r['runs']['height01']['stdout'] and (retry/'own-component.bin').read_bytes()==capsule.read_bytes(),ctr
    generic_source=REPO/'tests/macro_complete01/science03_pooled_window_probe.f90'
    snapshot=worker/generic_source.name;snapshot.write_bytes(generic_source.read_bytes());obj=worker/(snapshot.stem+'.o')
    cr=command([COMPILER,*flags,'-c',snapshot,'-o',obj],worker)
    r['fresh_objects'].append(dict(source=str(snapshot),source_sha256=sha(snapshot),original_source=str(generic_source.relative_to(REPO)),compile=cr,object=str(obj),object_sha256=sha(obj)))
    assert cr['returncode']==0,cr
    generic=worker/'generic.exe';grsp=worker/'generic-link.rsp'
    grsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*[e['object'] for e in entries[:-1]],*objects[:-1],obj,'-o',generic])+'\n')
    glink=command([COMPILER,'@'+str(grsp)],worker);assert glink['returncode']==0,glink
    r['generic']=dict(executable=str(generic),executable_sha256=sha(generic),link=glink,runs={})
    for label,mode in (('height01','window'),('seam','seam-window'),('full','full-window')):
        out=dest/('generic-'+label);out.mkdir();trial=command([generic,capsule,'.1','20000','1','256',mode],out)
        r['generic']['runs'][label]=trial;persist();assert trial['returncode']==0 and trial['seconds']<20,trial
        assert (out/'own-component.bin').read_bytes()==capsule.read_bytes()
    r.update(production_changed=False,current198_runtime_integration=False,original_periods_launched=0,full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/f'{opt}-result.json'):p.write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':run(sys.argv[1])
