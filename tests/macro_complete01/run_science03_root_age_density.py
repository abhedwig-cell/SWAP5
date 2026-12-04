"""Tiny arithmetic closure driven by accepted original source-owned point inputs."""
import json,sys
from pathlib import Path
from fractions import Fraction as F
import mpmath as mp
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
from qualify_science03_pooled_point_source import rows
from audit_science03_pooled_stock_native import parse
ROOT=PREVIOUS.parent;RAW=ROOT/'root-age-density';RAW.mkdir(exist_ok=True)
def run(opt):
    mp.mp.dps=75
    previous=json.loads((ROOT/'pooled-birth-point-source'/f'{opt}-result.json').read_text())
    n=1
    while (RAW/f'{opt}-{n:03d}').exists():n+=1
    dest=RAW/f'{opt}-{n:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-root-age-density-{n:03d}';worker.mkdir()
    r=dict(folder=str(dest),fresh_objects=[],runs={},compiler_sha256=sha(COMPILER),source_owner=str(ROOT/'pooled-birth-point-source'/f'{opt}-result.json'),source_owner_sha256=sha(ROOT/'pooled-birth-point-source'/f'{opt}-result.json'))
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    flags=['-'+opt,'-ffree-line-length-none','-I'+str(worker),'-J'+str(worker)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    objects=[]
    for label in ('src/process/macropore/mod_macropore_reference_disc.f90','src/process/macropore/mod_macropore_root_age_density.f90','tests/macro_complete01/science03_root_age_density_probe.f90'):
        p=REPO/label;s=worker/p.name;s.write_bytes(p.read_bytes());obj=worker/(p.stem+'.o');cr=command([COMPILER,*flags,'-c',s,'-o',obj],worker)
        row=dict(source=str(s),source_sha256=sha(s),original_source=label,compile=cr);r['fresh_objects'].append(row);persist();assert cr['returncode']==0,cr
        row.update(object=str(obj),object_sha256=sha(obj));objects.append(obj)
    exe=worker/'density.exe';r['link']=command([COMPILER,*flags,*objects,'-o',exe],worker);persist();assert r['link']['returncode']==0,r['link']
    r.update(executable=str(exe),executable_sha256=sha(exe))
    data=parse(Path(previous['input']).read_bytes());group=data['frames'][-2:];d=1;x=F.from_float(.1)
    t0,t1=map(F.from_float,group[0]['time'][:2]);A=sum(F.from_float(f['water_begin'][d]) for f in group)-F.from_float(group[1]['capacity_begin'][d])
    E=sum(F.from_float(f['water_end'][d]) for f in group)-F.from_float(group[1]['capacity_end'][d]);C=F.from_float(group[0]['capacity_begin'][d]);D=F.from_float(group[0]['capacity_end'][d])-C;B=E-A
    fraction=(x*C-A)/(B-x*D);derivative=(B*C-A*D)/((t1-t0)*(C+fraction*D)**2)
    tip_derivative=(B*C-A*D)/((t1-t0)*(C+D)**2)
    r.update(derivative_tip_exact=str(tip_derivative),input=str(previous['input']),input_sha256=sha(previous['input']),derivative_exact=str(derivative),fixtures={})
    for mode in ('phi','darcy','switch'):
        source=previous['runs']['darcy' if mode=='darcy' else 'phi']['stdout'];q=rows(source,'POINT_LAW')[0][1:]
        if mode=='switch':
            native=rows(source,'POINT_POTENTIAL')[0];q[10]=repr(float(q[10])*float(native[1])/float(native[2]))
        fixture=dest/(mode+'.txt');fixture.write_text(' '.join(q)+'\n'+str(mp.mpf(derivative.numerator)/derivative.denominator)+'\n'+str(mp.mpf(tip_derivative.numerator)/tip_derivative.denominator)+'\n')
        r['fixtures'][mode]=dict(path=str(fixture),sha256=sha(fixture),old_law=q)
        for cap in (20000,0):
            label=mode+('-zero' if cap==0 else '');out=dest/label;out.mkdir();trial=command([exe,fixture,str(cap)],out);r['runs'][label]=trial;persist()
            assert trial['returncode']==0 and trial['seconds']<20,trial
            print(opt,label,trial['stdout'],flush=True)
    build=json.loads((ROOT/'pooled-stock-host'/f'{opt}-dependency-build.json').read_text())
    for e in build['objects']:assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    r.update(all198_sources_objects_unchanged=True,production_dispatch_changed=False,original_periods_launched=0,full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/f'{opt}-result.json'):p.write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':run(sys.argv[1])
