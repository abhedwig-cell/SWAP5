"""One algebraically equivalent coefficient repair in an isolated native copy.

No production file or pristine donor is modified. Original bytes remain control.
"""
from decimal import Decimal as D,localcontext
import json
from pathlib import Path
import subprocess
import sys
import time
from science03_original_soil import Soil
from run_science03_common_contact_reference import SOILS
from run_science03_geometry import RES
from run_science03 import COMPILER,command,sha
from assess_science03_prepared_retention import ORIGINAL,RAW as PREVIOUS

RAW=PREVIOUS.parent/'stable-retention-fit';RAW.mkdir(exist_ok=True)
EXPANDED=b'(t105**2 - 2.0d0*t105*cofgen(2,i) + cofgen(2,i)**2)'
FACTORED=b'((t105 - cofgen(2,i))**2)'


class StableSoil(Soil):
    def identity(self):
        value=super().identity();value['provider']='ORIGINAL_NATIVE_EQUIVALENT_FACTORED_RETENTION_FIT_V1'
        value['pristine_source_sha256']=self.build['pristine_source_sha256']
        value['patch']='Expanded squared deficit replaced by its factored square in near-saturation b coefficient only'
        return value


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-stable-retention-fit'
    original=json.loads((SOILS/('soil-build-'+opt+'.json')).read_text());before=ORIGINAL.read_bytes()
    assert sha(ORIGINAL)==original['original_source_sha256'] and before.count(EXPANDED)==1
    if folder.exists():
        receipt=json.loads((RAW/(opt+'-build.json')).read_text())
        assert Path(receipt['source']).read_bytes()==before.replace(EXPANDED,FACTORED)
        assert sha(receipt['source'])==receipt['original_source_sha256']
        assert sha(receipt['library'])==receipt['library_sha256'] and sha(COMPILER)==receipt['compiler_sha256']
        assert sha(Path(__file__).with_name('science03_soil_probe.f90'))==receipt['probe_sha256']
        donor=Path(RES['O2']['path'])/'original-worker-reference/build/swap-obj'
        assert all(sha(donor/name)==digest for name,digest in receipt['pool'].items())
        return
    folder.mkdir(exist_ok=False)
    source=folder/'MOD_MvG_functions.f90';source.write_bytes(before.replace(EXPANDED,FACTORED))
    donor=Path(RES['O2']['path'])/'original-worker-reference';objects=donor/'build/swap-obj';tt=donor/'build/ttutil-obj'
    probe=Path(__file__).with_name('science03_soil_probe.f90')
    flags=['-'+opt,'-ffree-line-length-none','-I'+str(objects),'-I'+str(tt)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    logs=[]
    for path,name in ((source,'hydraulics.o'),(probe.resolve(),'probe.o')):
        row=command([COMPILER,*flags,'-c',path,'-o',folder/name],folder);logs.append(row);assert row['returncode']==0,row
    pool=[p for p in sorted(objects.glob('*.o')) if p.name not in ('swap_main.o','MOD_MvG_functions.o')]
    row=command([COMPILER,'-shared','-o',folder/'soil.dll',folder/'probe.o',folder/'hydraulics.o',*pool,tt/'libttutil.a'],folder)
    logs.append(row);assert row['returncode']==0,row
    receipt=dict(optimization=opt,scope='Only original native module rebuilt with one factored-square substitution; unchanged original O2 donor pool, not whole-model O0/O2.',
        original_source_sha256=sha(source),pristine_source_sha256=sha(ORIGINAL),probe_sha256=sha(probe),
        library=str(folder/'soil.dll'),library_sha256=sha(folder/'soil.dll'),compiler_sha256=sha(COMPILER),flags=flags,
        pool={p.name:sha(p) for p in pool},logs=logs,source=str(source))
    (RAW/(opt+'-build.json')).write_text(json.dumps(receipt,indent=2)+'\n')


def child(opt):
    begin=time.monotonic();build_receipt=json.loads((RAW/(opt+'-build.json')).read_text())
    old_receipt=json.loads((SOILS/('soil-build-'+opt+'.json')).read_text());rows=[];work=0
    for layer in range(1,9):
        old=Soil(old_receipt,layer);new=StableSoil(build_receipt,layer);c=new.coefficients();c0=old.coefficients()
        assert c[:41]==c0[:41] and len(c)==42
        seam=1.05*c[8];left=math_next(seam,-1);old_left=old.evaluate(left);old_right=old.evaluate(seam)
        new_left=new.evaluate(left);new_right=new.evaluate(seam);work+=4
        assert new_left==old_left and abs(new_right[0]-new_left[0])<2e-14 and abs(new_right[2]-new_left[2])<2e-13
        with localcontext() as ctx:
            ctx.prec=80;r,s,alfa,n,m,entry=[D.from_float(c[i]) for i in (0,1,3,5,6,8)]
            h0=D.from_float(seam);normal=(1+abs(alfa*entry)**n)**m
            t0=r+(s-r)*normal/(1+abs(alfa*h0)**n)**m
            C0=(s-r)*alfa*m*n*abs(alfa*h0)**(n-1)*normal/(1+abs(alfa*h0)**n)**(m+1)
            difference=t0-s;a=(difference-C0*h0)/(C0*h0*h0);ab=difference*difference/(C0*h0*h0)
            coefficient_reference=dict(a=str(a),ab=str(ab),theta_at_seam=str(t0),capacity_at_seam=str(C0),
                native_a_difference=str(D.from_float(c[40])-a),native_ab_difference=str(D.from_float(c[41])-ab))
            assert abs(D.from_float(new_right[0])-t0)<D('2e-14') and abs(D.from_float(new_right[2])-C0)<D('2e-13')
        controls=[]
        for h in (-100.,-60.,left,seam,-10.,-5.,-1.,-.01,0.,1.):
            original=old.evaluate(h);stable=new.evaluate(h);work+=2
            assert original[1]==stable[1]
            if h<seam or h>=0:assert original==stable
            inverse=None;independent_error=None
            if seam<=h<0:
                delta=stable[0]-c[1];inverse=max(seam,min(0.,delta/(c[41]-c[40]*delta)))
                checked=new.evaluate(inverse);work+=1
                assert abs(checked[0]-stable[0])<2e-14 and abs(inverse-h)<2e-10
                with localcontext() as ctx:
                    ctx.prec=80;hd=D.from_float(h)
                    theta80=s+ab*hd/(1+a*hd);C80=ab/(1+a*hd)**2
                    independent_error=[str(D.from_float(stable[0])-theta80),str(D.from_float(stable[2])-C80)]
                    assert abs(D(independent_error[0]))<D('2e-14') and abs(D(independent_error[1]))<D('2e-13')
            controls.append(dict(head=h,pristine=original,stable=stable,theta_change=stable[0]-original[0],
                inverse_head=inverse,independent80digit_theta_capacity_error=independent_error))
        rows.append(dict(layer=layer,old_theta_jump=old_right[0]-old_left[0],new_theta_jump=new_right[0]-new_left[0],
            old_capacity_jump=old_right[2]-old_left[2],new_capacity_jump=new_right[2]-new_left[2],
            coefficients_old=c0,coefficients_stable=c,independent80digit_coefficient_reference=coefficient_reference,controls=controls))
    assert work<=20000
    result=dict(optimization=opt,seconds=time.monotonic()-begin,work=work,rows=rows,
        source_sha256=sha(Path(__file__)),patched_native_sha256=build_receipt['library_sha256'],pristine_native_sha256=old_receipt['library_sha256'],
        max_old_theta_jump=max(abs(r['old_theta_jump']) for r in rows),max_new_theta_jump=max(abs(r['new_theta_jump']) for r in rows),
        max_new_capacity_jump=max(abs(r['new_capacity_jump']) for r in rows),
        dry_saturated_and_all_conductivity_controls_exact=True,all_selected_inverse_controls_pass=True,
        scope='Isolated eight original hydraulic layers and one equivalent coefficient expression. No prototype water/cut crossing, production provider repair, phase or field admission.')
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('optimization','seconds','work','max_old_theta_jump','max_new_theta_jump','max_new_capacity_jump')}))


def math_next(value,direction):
    import math
    return math.nextafter(value,math.inf if direction>0 else -math.inf)


if __name__=='__main__':
    if len(sys.argv)==2:child(sys.argv[1])
    elif len(sys.argv)==3 and sys.argv[1]=='--build':build(sys.argv[2])
    else:
        for opt in ('O0','O2'):
            for mode in ('build','control'):
                begin=time.monotonic();args=['--build',opt] if mode=='build' else [opt]
                r=subprocess.run([sys.executable,'-B',__file__,*args],capture_output=True,text=True,timeout=20)
                (RAW/(opt+'-'+mode+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
