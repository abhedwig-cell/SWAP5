"""Selected native factored spatial references and original native word ownership."""
import json,sys
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
ROOT=PREVIOUS.parent;RAW=ROOT/'native-hyperbolic';RAW.mkdir(exist_ok=True)
def run(opt):
    build=json.loads((ROOT/'pooled-stock-host'/f'{opt}-dependency-build.json').read_text());entries=build['objects']
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-native-hyperbolic-{number:03d}';worker.mkdir()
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
        'src/process/macropore/mod_macropore_pooled_point_source.f90','tests/macro_complete01/science03_owned_root_probe.f90'):
        p=REPO/label;s=worker/p.name;s.write_bytes(p.read_bytes());obj=worker/(p.stem+'.o');cr=command([COMPILER,*flags,'-c',s,'-o',obj],worker)
        row=dict(source=str(s),source_sha256=sha(s),original_source=label,compile=cr);r['fresh_objects'].append(row);persist();assert cr['returncode']==0,cr
        row.update(object=str(obj),object_sha256=sha(obj),modules={str(p):sha(p) for p in [*worker.glob('*.mod'),*worker.glob('*.smod')]});objects.append(obj)
    exe=worker/'factored.exe';rsp=worker/'link.rsp'
    rsp.write_text('\n'.join('"'+str(x).replace('\\','/')+'"' for x in [*flags,*[e['object'] for e in entries[:-1]],*objects,'-o',exe])+'\n')
    r['link']=command([COMPILER,'@'+str(rsp)],worker);persist();assert r['link']['returncode']==0,r['link']
    r.update(executable=str(exe),executable_sha256=sha(exe),link_response=str(rsp),link_response_sha256=sha(rsp))
    owner=json.loads((ROOT/'pooled-reference-publication'/f'{opt}-result.json').read_text());capsule=Path(owner['input'])
    assert sha(capsule)==owner['input_sha256'];r.update(input=str(capsule),input_sha256=sha(capsule))
    import mpmath as mp
    from fractions import Fraction as F
    from audit_science03_pooled_stock_native import parse
    mp.mp.dps=75;data=parse(capsule.read_bytes());group=data['frames'][-2:];d=1;x=F.from_float(.1)
    A=sum(F.from_float(f['water_begin'][d]) for f in group)-F.from_float(group[1]['capacity_begin'][d])
    E=sum(F.from_float(f['water_end'][d]) for f in group)-F.from_float(group[1]['capacity_end'][d])
    C=F.from_float(group[0]['capacity_begin'][d]);D=F.from_float(group[0]['capacity_end'][d])-C;B=E-A
    span=F.from_float(group[0]['time'][1])-F.from_float(group[0]['time'][0]);age=span*(1-(x*C-A)/(B-x*D));max_age=span*(1+A/B)
    exact_ratio=age/max_age;u=str(mp.sqrt(mp.mpf(exact_ratio.numerator)/exact_ratio.denominator))
    r['coordinate_squared_exact']=str(exact_ratio)
    from qualify_science03_pooled_enclosure import actual
    from qualify_science03_pooled_point_source import rows
    prior=json.loads(actual('SCIENCE03_POSITIVE_PROFILE_EVIDENCE.zip','qualification.json'))
    near=rows(prior['variants']['O0']['runs']['phi']['stdout'],'PROFILE_POINT')[0][9]
    for label,coordinate,domain,mode,cap in (('phi',u,2,'phi',20000),('near-tip',near,1,'phi',20000),('darcy',u,2,'darcy',20000),
        ('tip','0',2,'phi',20000),('tip-domain1','0',1,'phi',20000),('entry-domain1','1',1,'phi',20000),
        ('entry-domain2','1',2,'phi',20000),('tiny','1e-200',2,'phi',20000),('outside','1.1',2,'phi',20000),
        ('coordinate',u,2,'coordinate',20000),('guards',u,2,'guards',20000),('budget',u,2,'phi',9000),('late',u,2,'phi',9029)):
        out=dest/label;out.mkdir();trial=command([exe,capsule,coordinate,str(cap),'1',str(domain),mode],out);r['runs'][label]=trial;persist()
        assert trial['returncode']==0 and trial['seconds']<20,trial
        assert (out/'own-component.bin').read_bytes()==capsule.read_bytes()
        print(opt,label,trial['stdout'],flush=True)
    for label in ('phi','budget','late'):
        out=dest/label/'cold';out.mkdir();trial=command([exe,dest/label/'own-component.bin',u,'20000','1','2','phi'],out)
        r['runs'][label+'-cold']=trial;persist();assert trial['returncode']==0 and trial['stdout']==r['runs']['phi']['stdout'],trial
    r.update(production_dispatch_changed=False,current198_runtime_integration=False,original_periods_launched=0,full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/f'{opt}-result.json'):p.write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':run(sys.argv[1])
