"""Native geometry-history primitive against independent elementary real128."""
from decimal import Decimal as D,localcontext
import json
import math
from pathlib import Path
import struct
import subprocess
import sys
import time
from run_science03_water_supported_geometry import RAW as GEOMETRY
from run_science03_geometry import RES
from run_science03 import COMPILER,REPO,command,sha

RAW=GEOMETRY.parent/'material-reference-native';RAW.mkdir(exist_ok=True)
HERE=Path(__file__).parent
COMPONENT=REPO/'src/process/macropore/mod_macropore_material_reference.f90'


def load(p):return json.loads(p.read_text())


def state(path):
    data=path.read_bytes();assert data[:8]==b'S3WG0001' and len(data)==200
    assert struct.unpack_from('<2i',data,8)==(2,2)
    a=struct.unpack_from('<22d',data,24)
    return dict(S=a[:4],theta=a[4:8],age=a[8:12],capacity=a[12:16],water=a[16:20],dynamic=a[20:])


def cases(opt):
    oldpath=GEOMETRY/(opt+'-geometry-state.bin');newpath=GEOMETRY/(opt+'-geometry-direct-next.bin')
    old,new=map(state,(oldpath,newpath));rows=[]
    for cell in (0,1):
        for domain in (0,1):
            i=2*cell+domain;wet=old['water'][i]/old['capacity'][i]
            assert abs(wet-new['water'][i]/new['capacity'][i])<2e-14
            epoch=(1.,1.01,sum(old['capacity'][2*cell:2*cell+2]),sum(new['capacity'][2*cell:2*cell+2]),1.,10.,.5,.98)
            row=(f'actual-domain{domain+1}-cell{cell+1}',epoch,(0.,old['S'][i],wet,1.,1.01,1e-16,20000))
            rows.append(row)
    rows+=[('constant-born',(0.,.02,.05,.05,1.,10.,.5,.98),(0.,.1,.5,0.,.02,1e-16,20000)),
        ('capacity-increasing',(0.,.02,.1,.3,1.,10.,.5,.98),(0.,.1,.5,0.,.02,1e-15,20000)),
        ('negative-extrapolated-wall-square',(1.,1.01,.2,.1,1.,10.,.5,.98),(0.,.1,.5,1.,1.01,1e-16,20000)),
        ('zero-primitive-discriminant',(1.,2.,.5,0.,1.,10.,.5,.98),(0.,.1,.5,1.,2.,1e-15,20000)),
        ('old-age-stable-increment',(1e12,1e12+.001,.05,.05,1.,10.,.5,.98),(0.,.1,1.,1e12,1e12+.001,1e-20,20000)),
        ('contact-dies-within-epoch',(1.,1.1,.08,.06,1.,10.,.5,.98),(.5,.2,.7,1.,1.03,1e-16,20000)),
        ('birth-within-epoch',(0.,1.,.1,.25,1.,10.,.5,.98),(.25,.2,.3,.25,.7,1e-15,20000)),
        ('split-full',(0.,.02,.05,.09,1.,10.,.5,.98),(0.,.1,.5,0.,.02,1e-15,20000)),
        ('split-first',(0.,.02,.05,.09,1.,10.,.5,.98),(0.,.1,.5,0.,.01,1e-15,20000)),
        ('split-second',(0.,.02,.05,.09,1.,10.,.5,.98),(0.,.1,.5,.01,.02,1e-15,20000))]
    return rows,dict(old=str(oldpath),new=str(newpath),old_sha256=sha(oldpath),new_sha256=sha(newpath))


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-material-reference';folder.mkdir(exist_ok=True)
    flags=['-'+opt,'-ffree-line-length-none','-I'+str(folder),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    outputs={}
    for kind,sources in (('native',[COMPONENT,HERE/'science03_material_reference_probe.f90']),
            ('oracle',[HERE/'science03_reference_gauss.f90',HERE/'science03_material_reference_oracle.f90'])):
        exe=folder/(kind+'.exe');r=command([COMPILER,*flags,*sources,'-o',exe],folder)
        outputs[kind]=dict(recipe=r,executable=str(exe),source_sha256={str(p):sha(p) for p in sources})
        if r['returncode']==0:outputs[kind]['executable_sha256']=sha(exe)
        (RAW/(opt+'-build.json')).write_text(json.dumps(dict(compiler_sha256=sha(COMPILER),outputs=outputs),indent=2)+'\n')
        assert r['returncode']==0,r


def invoke(exe,epoch,args,label):
    def number(x):return str(D.from_float(x)) if isinstance(x,float) else str(x)
    path=RAW/(label+'-input.txt');path.write_text(' '.join(map(number,epoch))+'\n'+' '.join(map(number,args))+'\n')
    r=command([exe,path],RAW);(RAW/(label+'-native.json')).write_text(json.dumps(r,indent=2)+'\n');assert r['returncode']==0,r
    return r['stdout'].split()


def child(opt):
    begin=time.monotonic();buildrec=load(RAW/(opt+'-build.json'));executables={}
    for kind,row in buildrec['outputs'].items():
        assert sha(row['executable'])==row['executable_sha256'];executables[kind]=row['executable']
    rows,inputs=cases(opt);results={};max_error=D(0)
    for label,epoch,args in rows:
        n=invoke(executables['native'],epoch,args,opt+'-'+label)
        valid,status,work,panels=map(int,n[:4]);values=list(map(D,n[4:]));assert valid==status==1 and work<=20000 and panels<=256,(label,n)
        r=list(map(D,invoke(executables['oracle'],epoch,args,opt+'-'+label+'-oracle')));assert len(r)==6 and r[-1]<=20000
        exact,q32,q64=r[:3];assert abs(q32-q64)<D('1e-26') and abs(q64-exact)<D('1e-26'),(label,r)
        value,lo,hi,remainder,roundoff,endpoint,naive=values
        assert lo<=exact<=hi and remainder+roundoff<=D.from_float(args[5]),(label,values,exact)
        max_error=max(max_error,abs(exact-value))
        results[label]=dict(work=work,panels=panels,value=str(value),lower=str(lo),upper=str(hi),
            analytic_remainder=str(remainder),roundoff_allowance=str(roundoff),exact_real128=str(exact),
            difference=str(value-exact),endpoint_wall_only=str(endpoint),naive_age_subtraction=str(naive),
            oracle_primitive_A=str(r[3]),oracle_geometry_slope=str(r[4]),oracle_work=int(r[5]))
    full=results['split-full'];a=results['split-first'];b=results['split-second']
    split=abs(D(full['value'])-D(a['value'])-D(b['value']))
    bound=sum(D(x['analytic_remainder'])+D(x['roundoff_allowance']) for x in (full,a,b));assert split<=bound
    assert abs(D(results['actual-domain2-cell1']['value'])-D(results['actual-domain2-cell1']['endpoint_wall_only']))>D('1e-10')
    oldage=results['old-age-stable-increment'];assert abs(D(oldage['value'])-D(oldage['naive_age_subtraction']))>D('1e-14')
    label,epoch,args=next(row for row in rows if row[0]=='capacity-increasing')
    badargs=list(args);badargs[-1]=20;n=invoke(executables['native'],epoch,badargs,opt+'-work-refusal')
    assert list(map(int,n[:3]))==[0,2,21] and D(n[4])==0,n
    negatives={}
    for mode in ('birth_after_query','zero_reference_fraction','nonfinite_sorptivity','excessive_work_cap'):
        e=list(epoch);a=list(args)
        if mode=='birth_after_query':a[0]=.01
        elif mode=='zero_reference_fraction':e[-1]=0.
        elif mode=='nonfinite_sorptivity':a[1]=float('nan')
        else:a[-1]=20001
        n=invoke(executables['native'],e,a,opt+'-'+mode)
        assert int(n[0])==0 and D(n[4])==0;negatives[mode]=True
    result=dict(status='NATIVE_GEOMETRY_WEIGHTED_MATERIAL_REFERENCE_ELEMENTARY_ORACLE_AND_SPLIT_CONTROLS_PASSED',optimization=opt,
        seconds=time.monotonic()-begin,cases=results,maximum_absolute_reference_error=str(max_error),split_difference=str(split),
        split_error_allowance=str(bound),work_refusal=dict(cap=20,work=21,status=2,increment_unpublished=True),
        negative_controls=negatives,native_geometry_inputs=inputs,component_sha256=sha(COMPONENT),runner_sha256=sha(Path(__file__)),
        runtime_default_behavior_changed=False,original_periods_launched=0,original_day66_root='UNKNOWN',full_macro_goal_achieved=False)
    (RAW/(opt+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','optimization','seconds','maximum_absolute_reference_error','split_difference')}))


if __name__=='__main__':
    if len(sys.argv)==2:
        with localcontext() as ctx:ctx.prec=70;child(sys.argv[1])
    else:
        for opt in ('O0','O2'):build(opt)
        for opt in ('O0','O2'):
            begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt],capture_output=True,text=True,timeout=20)
            (RAW/(opt+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
            print(r.stdout or r.stderr,flush=True);assert r.returncode==0
