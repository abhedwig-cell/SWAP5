"""Bounded real128 disc controls, independently checked in complex mpmath."""
import json,sys,time
from pathlib import Path
import mpmath as mp
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
from run_science03_pooled_geometry_integral import quad
RAW=PREVIOUS.parent/'pooled-reference-disc';RAW.mkdir(exist_ok=True)
def run(opt):
    number=1
    while (RAW/f'{opt}-{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-{number:03d}';dest.mkdir();worker=Path(RES[opt]['path'])/f'worker-science03-reference-disc-{number:03d}';worker.mkdir()
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(worker),'-J'+str(worker)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    r=dict(folder=str(dest),fresh_objects=[],flags=flags,compiler_sha256=sha(COMPILER));objects=[]
    def persist():(dest/'partial-result.json').write_text(json.dumps(r,indent=2)+'\n')
    for label in ('src/process/macropore/mod_macropore_reference_disc.f90','tests/macro_complete01/science03_reference_disc_probe.f90'):
        p=REPO/label;s=worker/p.name;s.write_bytes(p.read_bytes());o=worker/(p.stem+'.o');cr=command([COMPILER,*flags,'-c',s,'-o',o],worker)
        row=dict(source=str(s),source_sha256=sha(s),compile=cr);r['fresh_objects'].append(row);persist();assert cr['returncode']==0,cr
        row.update(object=str(o),object_sha256=sha(o),modules={str(p):sha(p) for p in worker.glob('*.mod')});objects.append(o)
    exe=worker/'disc.exe';r['link']=command([COMPILER,*flags,*objects,'-o',exe],worker);persist();assert r['link']['returncode']==0,r['link']
    r.update(executable=str(exe),executable_sha256=sha(exe));r['trial']=command([exe],worker);persist();assert r['trial']['returncode']==0,r['trial']
    mp.mp.dps=90;inputs={};audits=[];started=time.monotonic();work=0
    for line in r['trial']['stdout'].splitlines():
        t=line.split()
        if t[0]=='DISC_INPUT':inputs[int(t[1])]=list(map(quad,t[2:]))
        elif t[0]=='DISC_RESULT':
            i,k=map(int,t[1:3]);c,radius,native_max=map(quad,t[3:]);ac,ar,bc,br,p=inputs[i];maximum=mp.mpf(0)
            for j in range(32):
                work+=1;assert work<=20000 and time.monotonic()-started<20
                angle=mp.pi*j/16;za=ac+ar*mp.exp(1j*angle);zb=bc+br*mp.exp(1j*(angle+mp.mpf('.37')))
                if k==1:truth=za+zb
                elif k==2:truth=za-zb
                elif k==3:truth=za*zb
                elif k==4:truth=za/zb
                else:truth=za**p
                maximum=max(maximum,abs(truth-c))
            assert maximum<=radius,(i,k,maximum,radius)
            audits.append(dict(case=i,operation=k,maximum=str(maximum),radius=str(radius)))
    assert len(audits)==25
    r['independent_audit']=dict(cases=audits,work=work,seconds=time.monotonic()-started,mpmath_version=mp.__version__)
    for p in (dest/'result.json',RAW/f'{opt}-result.json'):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,'REFERENCE_DISC_CONTROLS_PASS',work)
if __name__=='__main__':run(sys.argv[1])
