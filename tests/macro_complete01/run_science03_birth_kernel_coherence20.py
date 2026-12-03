"""Production kernel study on highprecision-derived binary S7 source fixtures.

No new source approximation is selected by the runtime. Partial-frame values
are independently reconstructed here; their production cost is NOT measured.
"""
import json,sys,time
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_cold_material import PREVIOUS
from run_science03_arrival_cold import sealed
RAW=PREVIOUS.parent/'birth-kernel-coherence20';RAW.mkdir(exist_ok=True)
def fixture():
    qualification=json.loads(sealed('SCIENCE03_ARRIVAL_EIGHT_VALUES_EVIDENCE.zip','qualification.json'))
    capture=json.loads(sealed('SCIENCE03_ARRIVAL_EIGHT_VALUES_EVIDENCE.zip','cost/O0/record.json'))
    baseline=json.loads(sealed('SCIENCE03_INCREMENTAL_INTEGRATED_EVIDENCE.zip','raw/integrated32/O0-result.json'))
    truth={float(t['day']):D(t['decimal']) for t in qualification['audit']['profiles']['O0']['independent']}
    table={}
    for line in baseline['runs'][0]['stdout'].splitlines():
        t=line.split()
        if t and t[0]=='ARRIVAL_FMR_FRAME' and t[2]=='1':table[int(t[1])]=list(map(float,t[4:]))
    queries={}
    for r in capture['runs']+capture['retry_runs']:
        for line in r['stderr'].splitlines():
            t=line.split()
            if t and t[0]=='ARRIVAL8_OLD_REFERENCE' and t[8]=='T':
                frame=next(i for i,f in table.items() if f[:2]==list(map(float,t[2:4])))
                queries[(frame,float(t[4]))]=(t[10],t[11])
    assert set(k[0] for k in queries)=={25,27,29}
    original_input=PREVIOUS.parent/'incremental-integrated20/O0-input.txt'
    assert sha(original_input)==baseline['input_sha256']
    lines=original_input.read_text().splitlines()
    with localcontext() as ctx:
        ctx.prec=100;B=lambda x:D.from_float(float(x));rule=[tuple(map(B,l.split())) for l in lines[2:10]]
        ts=B(.405);normal=ts-B(.055);alpha=B(.7873493975544719);smax=B(2.129973435840454)
        gamma=D(4)/B(10)*(1-B(.05)).sqrt();volume=B(.95)
        power=lambda z:(z.ln()*alpha).exp() if z else D(0)
        frames={i:list(map(B,f)) for i,f in table.items()}
        first=frames[1];initial=gamma*smax*power((ts-first[2])/normal)*first[6]/volume
        cases=[]
        for frame in (25,27,29):
            begin,end,theta0,theta1,c0,c1,wet0,wet1=frames[frame]
            atoms=[(begin,initial)]
            for idx,f in sorted(frames.items()):
                if idx>=frame:break
                left,right,t0,t1,_,_,w0,w1=f
                if w1==w0:continue
                for x,w in rule:
                    u=(x+1)/2;deficit=ts-t0+(t0-t1)*(1-u*u)
                    amplitude=gamma*smax*power(deficit/normal)*(w1-w0)*w*u/volume
                    atoms.append((begin-right+(right-left)*u*u,amplitude))
            binary=[(float(a),float(w)) for a,w in atoms];points=[]
            for (idx,q),raw in sorted(queries.items()):
                if idx!=frame:continue
                day=B(q);elapsed=day-begin
                prefix=sum(w*(a+elapsed).sqrt() for a,w in atoms)
                binary_prefix=sum(B(w)*(B(a)+elapsed).sqrt() for a,w in binary)
                binary_derivative=sum(B(w)/(2*(B(a)+elapsed).sqrt()) for a,w in binary)
                partial=D(0)
                if elapsed:
                    width=(wet1-wet0)*elapsed/(end-begin)
                    for x,w in rule:
                        u=(x+1)/2;deficit=ts-theta0+(theta0-theta1)*elapsed/(end-begin)*(1-u*u)
                        partial+=gamma*smax*power(deficit/normal)*width*w*u/volume*(elapsed*u*u).sqrt()
                assert abs(prefix+partial-truth[q])<D('1e-90')
                points.append(dict(day=q,raw=raw,physical_truth=str(truth[q]),prefix_truth=str(prefix),
                    binary_prefix_truth=str(binary_prefix),binary_derivative=str(binary_derivative),partial=str(partial),
                    input_conversion_difference=str(abs(prefix-binary_prefix))))
            cases.append(dict(frame=frame,begin=float(begin),end=float(end),atoms=binary,
                unrounded_atoms=[(str(a),str(w)) for a,w in atoms],points=points))
    text=[str(len(cases))]
    for c in cases:
        text.append(f"{c['frame']} {c['begin']:.17g} {c['end']:.17g} {len(c['atoms'])} {len(c['points'])} 1e-15")
        text += [f'{a:.17g} {w:.17g}' for a,w in c['atoms']]
        text += [f"{p['day']:.17g}" for p in c['points']]
    path=RAW/'frozen-input.txt';data='\n'.join(text)+'\n'
    if path.exists():assert path.read_text()==data
    else:path.write_text(data)
    (RAW/'fixture.json').write_text(json.dumps(dict(cases=cases,
        provenance='Accepted S7 actual frames/rule/queries. Binary kernel amplitudes/ages rounded from independent Decimal100 physical equations, not exported native prepared-atom words. No exact native coefficient or runtime binding claim.',
        full_macro_goal_achieved=False),indent=2)+'\n')
    return path
def run(opt):
    path=fixture();number=1
    while (RAW/f'{opt}-native{number:03d}').exists():number+=1
    dest=RAW/f'{opt}-native{number:03d}';dest.mkdir()
    worker=Path(RES[opt]['path'])/f'worker-science03-birth-kernel-coherence20-{number:03d}';worker.mkdir()
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(worker),'-J'+str(worker)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    objects=[]
    for label in ('src/process/macropore/mod_macropore_material_age_cache.f90','tests/macro_complete01/science03_birth_kernel_coherence20.f90'):
        src=REPO/label;obj=worker/(src.stem+'.o');digest=sha(src)
        recipe=command([COMPILER,*flags,'-c',src,'-o',obj],worker)
        objects.append(dict(source=label,source_sha256=digest,object=str(obj),object_sha256=sha(obj) if obj.exists() else None,recipe=recipe))
        (dest/'build.json').write_text(json.dumps(dict(objects=objects,compiler_sha256=sha(COMPILER)),indent=2)+'\n')
        assert recipe['returncode']==0 and sha(src)==digest,recipe
    exe=worker/'study.exe';link=command([COMPILER,*flags,*[e['object'] for e in objects],'-o',exe],worker)
    assert link['returncode']==0,link
    native=command([exe,path],worker)
    r=dict(objects=objects,modules={str(p):sha(p) for p in worker.glob('*.mod')},compiler_sha256=sha(COMPILER),flags=flags,
        link=link,executable=str(exe),executable_sha256=sha(exe),input_sha256=sha(path),native=native,folder=str(dest),
        full_macro_goal_achieved=False)
    for p in (dest/'result.json',RAW/(opt+'-result.json')):p.write_text(json.dumps(r,indent=2)+'\n')
    print(opt,native['returncode'],native['stdout'][:1600],native['stdout'][-100:]);assert native['returncode']==0,native
if __name__=='__main__':run(sys.argv[1])
