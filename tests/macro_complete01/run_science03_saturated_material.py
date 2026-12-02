"""Selected native signed saturated branch, independent SPD pressure/inventory audit.

Each compiler and native call is bounded at20s. This is not a filling event
or a full application qualification. Raw results live outside OneDrive.
"""
import importlib.util
import json
import math
import re
import sys
from decimal import Decimal as D, localcontext
from pathlib import Path
from run_science03 import REPO, COMPILER, command, sha
from run_science03_geometry import RES
from run_science03_fmr_material import RAW as PREVIOUS

RAW=PREVIOUS.parent/'saturated-material-native'
RAW.mkdir(exist_ok=True)
HERE=Path(__file__).parent


def build(opt,seed_name='science03_saturated_material_probe.f90',folder_name='worker-science03-saturated-material',output=None):
    output=RAW if output is None else Path(output)
    spec=importlib.util.spec_from_file_location('sat_dependencies',REPO/'tests/support/augment_bartholomeus_backend_sources.py')
    dep=importlib.util.module_from_spec(spec);spec.loader.exec_module(dep)
    dep.USE_RE=re.compile(dep.USE_RE.pattern.replace(r'use\s*',r'use\b\s*'),dep.USE_RE.flags)
    seed=HERE/seed_name;stub=HERE/'science03_fmr_material_stubs.f90'
    ordered,_=dep.strict_closure(REPO,[seed.relative_to(REPO).as_posix()],
        [stub.relative_to(REPO).as_posix(),seed.relative_to(REPO).as_posix()])
    sources=list(ordered[:-1])+[REPO/'src/legacy/b1_10_port/headcalc.f90',seed]
    folder=Path(RES[opt]['path'])/folder_name;folder.mkdir(exist_ok=True)
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(folder),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    records=[]
    for src in sources:
        obj=folder/(src.stem+'.o');r=command([COMPILER,*flags,'-c',src,'-o',obj],folder)
        entry=dict(source=src.relative_to(REPO).as_posix(),source_sha256=sha(src),recipe=r)
        records.append(entry)
        (output/(opt+'-build.json')).write_text(json.dumps(dict(complete=False,objects=records),indent=2)+'\n')
        assert r['returncode']==0,r
        entry.update(object=str(obj),object_sha256=sha(obj))
    exe=folder/'native.exe';link=command([COMPILER,*flags,*[e['object'] for e in records],'-o',exe],folder)
    assert link['returncode']==0,link
    b=dict(complete=True,objects=records,link=link,compiler_sha256=sha(COMPILER),flags=flags,
        executable=str(exe),executable_sha256=sha(exe),
        modules={p.name:sha(p) for p in folder.glob('*.mod')})
    (output/(opt+'-build.json')).write_text(json.dumps(b,indent=2)+'\n')
    print(opt,'SATURATED_BUILD_PASS',len(records),flush=True)


def coefficients(mode,water):
    # Independent high precision wall integral and 2x2 pressure equations.
    # Input binary64 constants are frozen exactly; log/pi match the explicitly
    # declared library constants. No production result seeds the oracle.
    B=lambda x:D.from_float(float(x))
    F=B(.95);C=B(.05);E=8*B(1.5)/D(100);front=water[0]/C
    z=[front,D(1)];hp=[front,1+front];a=[];s=[]
    for wet,head in zip(z,hp):
        dry=1-wet
        g=(dry/(D(100)/8+dry*dry+10*B(math.log(10))*dry/B(math.pi)) if mode==1 else 16*B(1.5)*dry/100)
        a.append(E*(head*wet-wet*wet/2));s.append(E*wet+g)
    A=F+s[0];Bv=F+s[1];r0=a[0]-F;r1=a[1]+F;det=A*Bv-F*F
    assert det>0 and s[0]>0 and s[1]>0
    heads=[(r0*Bv+F*r1)/det,(A*r1+F*r0)/det]
    assert min(heads)>0
    return heads,a,s


def route(opt,mode):
    mode=int(mode);build=json.loads((RAW/(opt+'-build.json')).read_text())
    assert build['complete'] and sha(build['executable'])==build['executable_sha256']
    for e in build['objects']:
        assert sha(REPO/e['source'])==e['source_sha256'] and sha(e['object'])==e['object_sha256']
    B=lambda x:D.from_float(float(x))
    with localcontext() as ctx:
        ctx.prec=75
        oldwater=[B(.04),B(.05)];initial,_,_=coefficients(mode,oldwater)
        source=(PREVIOUS/(opt+'-fmr-input.txt')).read_text().splitlines()[1:]
        path=RAW/(opt+f'-mode{mode}-input.txt')
        path.write_text('\n'.join(source)+f'\n{mode} '+ ' '.join(map(str,initial))+'\n')
        run=command([build['executable'],path,RAW],RAW)
        receipt=RAW/(opt+f'-mode{mode}-result.json')
        result=dict(native=run,input_sha256=sha(path),executable_sha256=build['executable_sha256'])
        receipt.write_text(json.dumps(result,indent=2)+'\n')
        assert run['returncode']==0,run
        audits=[];dt=D(2)**(-12)
        for label in ('SATURATED_NATIVE_PASS','SATURATED_FOLLOW_PASS'):
            tok=next(l.split() for l in run['stdout'].splitlines() if l.startswith(label))
            counters=list(map(int,tok[1:6]));v=list(map(B,tok[6:]));assert len(v)==6
            h=v[:2];water=v[2:4];flux=v[4:];oracle,a,s=coefficients(mode,water)
            # Raw independent same-state flux, each matrix cell and pool balance.
            j=[a[i]-s[i]*h[i] for i in range(2)]
            face=B(.95)*(h[0]-h[1]+1)
            residual=[dt*(-face+j[0]),dt*(face+j[1])]
            pool=sum(water[i]-oldwater[i] for i in range(2))-dt*(1-sum(j))
            inventory=sum(water[i]-oldwater[i] for i in range(2))-dt
            assert max(map(abs,[*residual,pool]))<=D('2e-15')
            assert abs(inventory)<=D('2e-14')
            assert max(abs(h[i]-oracle[i]) for i in range(2))<D('1e-11')
            assert max(abs(flux[i]-j[i]) for i in range(2))<D('2e-15')
            assert counters[1]<=20000 and counters[3]>0
            audits.append(dict(counters=counters,values=list(map(str,v)),independent_head=list(map(str,oracle)),
                cell_residual_cm=list(map(str,residual)),pool_residual_cm=str(pool),inventory_cm=str(inventory),
                flux_error=list(map(str,[flux[i]-j[i] for i in range(2)]))))
            oldwater=water
        result.update(status='NATIVE_SIGNED_SATURATED_TWO_CELL_BRANCH_AND_DECODED_FOLLOW_UP_PASS',
            optimization=opt,swsep=mode,audits=audits,full_macro_goal_achieved=False,original_day66_root='UNKNOWN',
            whole_scientific_route='C',scope='One fixed P1 pool, all saturated, growth only. No hydraulic event solve or full cold FMR admission.')
        receipt.write_text(json.dumps(result,indent=2)+'\n')
        print(opt,mode,result['status'],run['seconds'],flush=True)


def negative(opt):
    b=json.loads((RAW/(opt+'-build.json')).read_text());folder=Path(b['executable']).parent/'singular-base-control'
    folder.mkdir(exist_ok=True)
    relative='src/runtime/mod_macropore_pooled_material_provider.f90'
    text=(REPO/relative).read_text()
    begin=text.index('      if(self%inactive_saturated)then\n        ! Put the actual local pressure sensitivity')
    end=text.index('      endif',begin)+len('      endif\n')
    src=folder/Path(relative).name;src.write_text(text[:begin]+text[end:])
    flags=[f for f in b['flags'] if not f.startswith('-J')]+['-J'+str(folder)]
    obj=folder/'negative.o';compile_result=command([COMPILER,*flags,'-c',src,'-o',obj],folder)
    assert compile_result['returncode']==0,compile_result
    # Same complete public type ABI, only the deliberately removed algebraic
    # diagonal split differs. No weaker source or mass law in this control.
    assert sha(folder/'mod_macropore_pooled_material_provider.mod')==b['modules']['mod_macropore_pooled_material_provider.mod']
    objects=[str(obj) if e['source']==relative else e['object'] for e in b['objects']]
    exe=folder/'negative.exe';link=command([COMPILER,*flags,*objects,'-o',exe],folder)
    assert link['returncode']==0,link
    runs=[]
    for mode in (0,1):
        r=command([exe,RAW/(opt+f'-mode{mode}-input.txt'),RAW],folder);runs.append(r)
        assert r['returncode']!=0 and 'native-solve-refused' in r['stdout'],r
        assert 'SAT_REFUSED' in r['stdout'] and 'SATURATED_NATIVE_PASS' not in r['stdout']
    result=dict(status='ACTUAL_UNSPLIT_SINGULAR_BASE_NEGATIVE_REFUSES_BOTH_LAWS',compile=compile_result,link=link,
        source=str(src),source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),
        executable=str(exe),executable_sha256=sha(exe),runs=runs)
    (RAW/(opt+'-singular-base-control.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(opt,result['status'],flush=True)


if __name__=='__main__':
    if len(sys.argv)==2:build(sys.argv[1])
    elif sys.argv[2]=='negative':negative(sys.argv[1])
    else:route(*sys.argv[1:])
