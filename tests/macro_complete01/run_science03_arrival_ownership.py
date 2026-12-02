"""Selected left/right pressure discriminator; never publishes a host event."""
import json
from decimal import Decimal as D,localcontext
from pathlib import Path
from run_science03 import REPO,RECORD,COMPILER,command,sha
from run_science03_arrival_source import RAW as SOURCE

RAW=SOURCE.parent/'arrival-ownership';RAW.mkdir(exist_ok=True)
PROBE=Path(__file__).with_name('science03_arrival_ownership_probe.f90')


def run(opt):
    b=json.loads((SOURCE/(opt+'-build.json')).read_text());folder=Path(b['executable']).parent
    out=folder/'ownership.exe';src=REPO/'src/process/macropore/mod_macropore_signed_saturated_exchange.f90'
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none']
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow']
    build=command([COMPILER,*flags,src,PROBE,'-o',out],folder);assert build['returncode']==0,build
    result=json.loads((SOURCE/(opt+'-result.json')).read_text())
    row=next(l.split()[3:] for l in result['native']['stdout'].splitlines() if l.startswith('ARRIVAL_SOURCE_ROOT '))
    # day,duration,wet,hLower,dM,Jleft,T,oldex,youngex,cut,margin,residual
    day,dt,wet,hl,dm,jleft=map(float,row[:6])
    path=RAW/(opt+'-input.txt');path.write_text(' '.join(format(v,'.17g') for v in (dt,wet,hl,dm,jleft))+'\n')
    r=command([out,path],RAW);assert r['returncode']==0,r
    lines={l.split()[0]:l.split()[1:] for l in r['stdout'].splitlines()}
    with localcontext() as c:
        c.prec=75;B=D.from_float;z=B(wet);F=B(.95);E=D('.12');duration=B(dt)
        gu=E*(2-z);u0=E*z*z/2;l0=E*(z+D('.5'))
        det=(F+gu)*(F+E)-F*F
        hu=((u0-F)*(F+E)+F*(F+l0))/det
        hr=((F+gu)*(F+l0)+F*(u0-F))/det
        ju=u0-gu*hu;jl=l0-E*hr;face=F*(hr-hu-1)
        assert hu>0 and hr>0 and abs(ju+jl)<D('1e-70')
        assert max(abs(face+ju),abs(-face+jl))<D('1e-70')
        at_left=u0;missing=duration*(B(jleft)-at_left)
        # Closing memory changes the source while pressure and stock are held.
        assert missing>D('1e-12')
        native=list(map(D,lines['OWNERSHIP_RIGHT']))
        expected=[hu,hr,ju,jl,face]
        assert all(abs(n-e)<D('2e-15') for n,e in zip(native,expected))
        discarded=[B(dm)-duration*(face+ju),-duration*(-face+jl)]
        assert discarded[0]>D('7e-7')
        audit=dict(right_heads_cm=list(map(str,[hu,hr])),right_rates_cm_day=list(map(str,[ju,jl])),
            zero_storage_algebraic_rows=list(map(str,[face+ju,-face+jl])),
            close_at_left_interval_source_defect_cm=str(missing),
            substituting_right_pressure_into_previous_interval_residual_cm=list(map(str,discarded)))
    receipt=dict(status='SELECTED_LEFT_RIGHT_OWNERSHIP_DISCRIMINATOR_PASS_HOST_PENDING',native=r,audit=audit,
        source_checkpoint='f7c48aeceb',input_sha256=sha(path),build=build,
        source_sha256={p.relative_to(REPO).as_posix():sha(p) for p in (src,PROBE,Path(__file__))},
        compiler_sha256=sha(COMPILER),executable=str(out),executable_sha256=sha(out),host_event_admitted=False)
    (RAW/(opt+'-result.json')).write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(audit))


if __name__=='__main__':
    import sys
    run(sys.argv[1])
