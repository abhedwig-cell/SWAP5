"""Three-source native arithmetic closure on the six captured supports."""
import json,sys,math
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_cold_material import PREVIOUS
from run_science03_geometry import RES
from run_science03_arrival_cold import sealed
RAW=PREVIOUS.parent/'two-sided-native20';RAW.mkdir(exist_ok=True)

def fixture():
    trace=json.loads(sealed('SCIENCE03_BOUNDED_LOCATOR_EVIDENCE.zip','raw/bounded-location20/O0-clock.json'))
    selected=json.loads(sealed('SCIENCE03_BOUNDED_LOCATOR_EVIDENCE.zip','raw/bounded-location20/two-sided-bound.json'))
    rule=sealed('SCIENCE03_INCREMENTAL_INTEGRATED_EVIDENCE.zip','raw/integrated32/O0-input.txt').decode().splitlines()[11:35]
    cases=[]
    with localcontext() as ctx:
        ctx.prec=100;B=lambda v:D.from_float(float(v));eps=D(2)**-52
        for case in selected['cases']:
            day=D(case['day']);rows={}
            for line in trace['runs'][case['route']]['stderr'].splitlines():
                t=line.split()
                if t and t[0]=='BOUNDED_CLOCK' and B(t[1])==day and B(t[-1])>=1:rows[int(t[2])]=t
            for frame,t in sorted(rows.items()):
                begin,end,speed,base,L,M,Terror,Tnow,A,dc,tau,span,oldE,ratio=map(B,t[3:])
                e=Terror+128*eps/(1-128*eps)*(Tnow+Terror)+M*8*eps*max(D(1),abs(day))
                eword=math.nextafter(float(e),math.inf)
                p=[float(v) for v in (L,M,eword,A,B(.7873493975544719),speed,tau,span,base,dc,day-B(1+7*2**-20))]
                cases.append(dict(id=len(cases)+1,route=case['route'],day=str(day),frame=frame,parameters=p,nframes=30,
                    error_before_outward_conversion=str(e),conditional=next(r for r in case['supports'] if r['frame']==frame)))
    assert len(cases)==6
    text='24\n'+'\n'.join(rule)+'\n6\n'+'\n'.join(str(c['id'])+' '+' '.join(format(v,'.17g') for v in c['parameters'])+' 30' for c in cases)+'\n'
    path=RAW/'frozen-input.txt'
    if path.exists():assert path.read_text()==text
    else:path.write_text(text)
    (RAW/'fixture.json').write_text(json.dumps(dict(cases=cases),indent=2)+'\n')
    return path

def run(opt):
    inp=fixture();number=1
    while (RAW/f'{opt}-native{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-native{number:03d}';dest.mkdir()
    worker=Path(RES[opt]['path'])/f'worker-science03-two-sided-native20-{number:03d}';worker.mkdir()
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(worker),'-J'+str(worker)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    objects=[]
    for label in ('src/process/macropore/mod_macropore_excess_enclosure.f90','src/process/macropore/mod_macropore_two_sided_excess.f90','tests/macro_complete01/science03_two_sided_native20.f90'):
        src=REPO/label;obj=worker/(src.stem+'.o');digest=sha(src)
        cr=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
        objects.append(dict(source=label,source_sha256=digest,object=str(obj),object_sha256=sha(obj) if obj.exists() else None,compile=cr))
        (dest/'build.json').write_text(json.dumps(dict(objects=objects,compiler_sha256=sha(COMPILER)),indent=2)+'\n')
        assert cr['returncode']==0 and sha(src)==digest,cr
    exe=worker/'probe.exe';link=command([COMPILER,*flags,*[e['object'] for e in objects],'-o',exe],worker)
    assert link['returncode']==0,link
    native=command([exe,inp],dest)
    r=dict(objects=objects,modules={str(p):sha(p) for p in worker.glob('*.mod')},compiler_sha256=sha(COMPILER),flags=flags,
        link=link,executable=str(exe),executable_sha256=sha(exe),input_sha256=sha(inp),native=native,folder=str(dest),full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,native['returncode'],native['stdout'],native['stderr']);assert native['returncode']==0,native

if __name__=='__main__':run(sys.argv[1])
