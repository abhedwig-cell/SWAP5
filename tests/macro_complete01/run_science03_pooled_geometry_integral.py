"""Direct selected real128 Gamma controls, independent analytic primitive."""
import json,sys
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
RAW=PREVIOUS.parent/'pooled-geometry-integral';RAW.mkdir(exist_ok=True)

def quad(text):
    # 36 significant printed digits uniquely roundtrip a normal IEEE binary128.
    x=mp.mpf(text)
    if not x:return x
    m,e=mp.frexp(x)
    return mp.ldexp(mp.nint(m*mp.mpf(2)**113),e-113)

def run(opt):
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir()
    worker=Path(RES[opt]['path'])/f'worker-science03-pooled-geometry-integral-{number:03d}';worker.mkdir()
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(worker),'-J'+str(worker)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    result=dict(folder=str(dest),flags=flags,compiler_sha256=sha(COMPILER),fresh_objects=[])
    def persist():(dest/'partial-result.json').write_text(json.dumps(result,indent=2)+'\n')
    objects=[]
    for label in ('src/process/macropore/mod_macropore_pooled_geometry_integral.f90','tests/macro_complete01/science03_pooled_geometry_integral_probe.f90'):
        p=REPO/label;s=worker/p.name;s.write_bytes(p.read_bytes());o=worker/(p.stem+'.o')
        cr=command([COMPILER,*flags,'-c',s,'-o',o],worker)
        row=dict(source=str(s),source_sha256=sha(s),compile=cr);result['fresh_objects'].append(row);persist();assert cr['returncode']==0,cr
        row.update(object=str(o),object_sha256=sha(o),modules={str(p):sha(p) for p in worker.glob('*.mod')});objects.append(o)
    exe=worker/'geometry.exe';result['link']=command([COMPILER,*flags,*objects,'-o',exe],worker)
    persist();assert result['link']['returncode']==0,result
    result.update(executable=str(exe),executable_sha256=sha(exe));result['trial']=command([exe],worker);persist()
    assert result['trial']['returncode']==0,result['trial']
    mp.mp.dps=90;audits=[]
    for line in result['trial']['stdout'].splitlines():
        t=line.split()
        if t[0]!='GEOMETRY_INCREMENT':continue
        a,b,v0,v1,tol,value,error,coefficient=map(quad,t[2:10]);status,work,panels=map(int,t[10:13])
        if t[-1]=='T':
            slope=(v1-v0)/(b-a);A=1-v0+slope*a;B=-slope
            # Selected cases permit a positive A. Use an independently adaptive
            # high precision root-age integral even near complete closure.
            r0=mp.sqrt(a);r1=mp.sqrt(b)
            oracle=coefficient*mp.quad(lambda u:mp.sqrt(A+B*u*u),[r0,r1])
            difference=abs(value-oracle)
            assert difference<=error,(t,difference,error)
            audits.append(dict(case=int(t[1]),status=status,work=work,panels=panels,error=str(difference),allowance=str(error),inputs='Exact IEEE binary128 roundtrip from36 significant digits'))
        else:
            assert status in (3,4) and work<=20000
            audits.append(dict(case=int(t[1]),status=status,work=work,panels=panels,refusal=True))
    assert len(audits)==7
    result['independent_audit']=audits
    for p in (dest/'result.json',RAW/f'{opt}-result.json'):p.write_text(json.dumps(result,indent=2)+'\n')
    print(opt,json.dumps(audits))

if __name__=='__main__':run(sys.argv[1])
