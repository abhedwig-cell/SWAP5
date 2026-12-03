"""Bounded schema3 reference proposals; explicit fixed-rule outer uncertainty."""
import json,sys
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'pooled-reference';RAW.mkdir(exist_ok=True)

def run(opt):
    b=json.loads((ROOT/'pooled-stock-host'/f'{opt}-dependency-build.json').read_text());entries=b['objects']
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-pooled-reference-{number:03d}';worker.mkdir()
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    flags=[f for f in entries[-1]['flags'] if not f.startswith(('-I','-J'))]+['-I'+b['worker'],'-I'+str(worker),'-J'+str(worker)]
    r=dict(build=b,folder=str(dest),fresh_objects=[],runs={},rules={},mpmath_version=mp.__version__,compiler_sha256=sha(COMPILER))
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    objects=[]
    for label in ('src/process/macropore/mod_macropore_pooled_contact_path.f90','src/process/macropore/mod_macropore_pooled_geometry_integral.f90','src/process/macropore/mod_macropore_pooled_reference.f90','tests/macro_complete01/science03_pooled_reference_probe.f90'):
        source=REPO/label;snapshot=worker/source.name;snapshot.write_bytes(source.read_bytes());obj=worker/(source.stem+'.o')
        cr=command([COMPILER,*flags,'-c',snapshot,'-o',obj],worker)
        e=dict(source=str(snapshot),source_sha256=sha(snapshot),original_source=label,compile=cr)
        r['fresh_objects'].append(e);persist();assert cr['returncode']==0,cr
        e.update(object=str(obj),object_sha256=sha(obj),modules={str(p):sha(p) for p in worker.glob('*.mod')});objects.append(obj)
    exe=worker/'reference.exe';rsp=worker/'link.rsp'
    rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*[e['object'] for e in entries[:-1]],*objects,'-o',exe])+'\n')
    lr=command([COMPILER,'@'+str(rsp)],worker);assert lr['returncode']==0,lr
    r.update(executable=str(exe),executable_sha256=sha(exe),link=lr,link_response=str(rsp),link_response_sha256=sha(rsp))
    native=json.loads((ROOT/'pooled-stock-native'/f'{opt}-result.json').read_text());capsule=Path(native['folder'])/'schema3.bin';assert sha(capsule)==native['schema3_sha256']
    r.update(input=str(capsule),input_sha256=sha(capsule))
    for nq in (8,16,32,64):
        with mp.workdps(80):x,w=mp.gauss_quadrature(nq,'legendre')
        p=dest/f'gauss{nq}.txt';p.write_text(str(nq)+'\n'+'\n'.join(f'{float(a):.17g} {float(b):.17g}' for a,b in zip(x,w))+'\n')
        r['rules'][str(nq)]=dict(path=str(p),sha256=sha(p))
    for mode,nq in (('base',8),('cycle',8),('cycle',16),('cycle',32),('calibrated',8),('calibrated',16),('calibrated',32),('calibrated',64)):
        key=f'{mode}-{nq}';out=dest/key;out.mkdir();trial=command([exe,capsule,r['rules'][str(nq)]['path'],mode],out)
        r['runs'][key]=trial;persist();assert trial['returncode']==0,trial
        assert trial['seconds']<20
        cold=out/'cold';cold.mkdir()
        ctr=command([exe,out/'input-state.bin',r['rules'][str(nq)]['path'],mode,'cold'],cold)
        trial['cold']=ctr;trial['component_sha256']=sha(out/'input-state.bin');persist()
        assert ctr['returncode']==0 and ctr['seconds']<20,ctr
        assert ctr['stdout']==trial['stdout'] and sha(cold/'input-state.bin')==trial['component_sha256']
        print(opt,key,'\n'.join(l for l in trial['stdout'].splitlines() if l.lstrip().startswith(('REFERENCE_FULL','POOLED_REFERENCE_PROBE_PASS'))),flush=True)
    r.update(production_default_changed=False,original_model_periods_launched=0,full_macro_goal_achieved=False,outer_spatial_error_qualified=False)
    for p in (dest/'result.json',RAW/f'{opt}-result.json'):p.write_text(json.dumps(r,indent=2)+'\n')

if __name__=='__main__':run(sys.argv[1])
