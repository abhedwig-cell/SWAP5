"""Reconstruct retained nonlinear source clocks; no model period reruns."""
from decimal import Decimal as D,localcontext
import hashlib
import json
import math
from pathlib import Path
import struct
import subprocess
import sys
import time
from types import SimpleNamespace
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_water_supported_geometry import RAW as GEOMETRY
from science03_flat_active_history import FlatOwner,HistoryFrame

RAW=GEOMETRY.parent/'history-reference-native';RAW.mkdir(exist_ok=True)
HERE=Path(__file__).parent
COMPONENT=REPO/'src/process/macropore/mod_macropore_history_reference.f90'


def load(p):return json.loads(Path(p).read_text())


def static(opt,ns):
    label='16'+(f'-source{ns}' if ns!=8 else '')
    path=RAW.parent/'endpoint-history'/(opt+'-'+label+'-step16.bin')
    data=path.read_bytes();assert data[:8]==b'S3H00004' and hashlib.sha256(data[40:]).digest()==data[8:40]
    v=json.loads(data[40:]);s=v['state'];b=s['epoch']['births'];nodes=v['identity']['active_material_quadrature']
    assert len(b)==16 and len(nodes)==ns
    last=b[-1];duration=last['end']-last['begin']
    queries=[s['time'],(last['begin']+last['end'])/2]+[last['end']-duration*((x+1)/2)**2 for x,w in nodes]
    frames=[dict(begin=f['begin'],end=f['end'],theta0=f['theta0'],theta1=f['theta1'],
        C0=[.05],C1=[.05],upper0=[f['left']],upper1=[f['right']]) for f in b]
    view=object.__new__(FlatOwner);view.reference=SimpleNamespace(seed=SimpleNamespace(smax=2.129973435840454,
        range=.405-.055,alpha=.7873493975544719),gamma=.4*math.sqrt(.95),nodes=nodes)
    used=[0]
    def tick():
        used[0]+=1
        if used[0]>20000:raise ValueError('Retained Python assessor work cap')
    old=[view.value(tuple(HistoryFrame(**f) for f in b),t,tick) for t in queries]
    return dict(nd=1,nodes=nodes,header=[s['time'],s['epoch']['begin'],s['epoch']['reference'],1.,10.,.95,
            .405,.055,2.129973435840454,.7873493975544719,2e-15],P=[1.],frames=frames,queries=queries,
        provenance=dict(path=str(path),sha256=sha(path),retained_python_values=old,retained_python_work=used[0],
            python_clock_sha256=sha(HERE/'science03_flat_active_history.py'),meaning='Actual retained16step endpoint history; no trajectory regenerated.'))


def geometry_cap(path):
    data=Path(path).read_bytes();assert len(data)==200 and data[:8]==b'S3WG0001'
    values=struct.unpack_from('<22d',data,24)
    return list(values[12:14])


def dynamic(opt,growing):
    old=GEOMETRY/(opt+'-geometry-state.bin');new=GEOMETRY/(opt+'-geometry-direct-next.bin')
    C0,C1=geometry_cap(old),geometry_cap(new)
    native=static(opt,8);nodes=native['nodes']
    a,b,d=([.1,.05],[.2,.1],[.25,.12]) if growing else ([1.,.5],[1.,.5],[1.,.5])
    theta=(.4049,.4046,.4044) if growing else (.4046,.4046,.4046)
    frames=[dict(begin=0.,end=1.,theta0=theta[0],theta1=theta[1],C0=C0,C1=C0,upper0=a,upper1=b),
        dict(begin=1.,end=1.01,theta0=theta[1],theta1=theta[2],C0=C0,C1=C1,upper0=b,upper1=d)]
    return dict(nd=2,nodes=nodes,header=[1.01,0.,0.,1.,10.,.95,.405,.055,2.129973435840454,.7873493975544719,2e-15],
        P=[.5,.5],frames=frames,queries=[1.01,.5,1.005],provenance=dict(old_geometry=str(old),new_geometry=str(new),
            old_sha256=sha(old),new_sha256=sha(new),meaning='Original qualified supported-capacity followup, first cell; declared theta/contact recipes for common-reference component only. No coupled hydraulic trajectory claimed.',growing=growing))


def write(path,case):
    def number(x):return str(D.from_float(x)) if isinstance(x,float) else str(x)
    rows=[[case['nd'],len(case['frames']),len(case['nodes']),len(case['queries'])],case['header'],case['P'],*case['nodes']]
    for f in case['frames']:
        rows.extend(([f['begin'],f['end'],f['theta0'],f['theta1']],f['C0']+f['C1']+f['upper0']+f['upper1']))
    rows.extend([[t] for t in case['queries']]);path.write_text('\n'.join(' '.join(map(number,row)) for row in rows)+'\n')


def wrong_endpoint_wall(case):
    current,activation,cache,H,diam,F,ts,tr,smax,alpha,tol=case['header'];value=0.
    final_C=sum(case['frames'][-1]['C1'])
    for domain,P in enumerate(case['P']):
        factor=(4*P/diam)*math.sqrt(1-final_C/H)/F
        initial=case['frames'][0];S0=smax*((ts-initial['theta0'])/(ts-tr))**alpha
        value+=factor*S0*initial['upper0'][domain]*math.sqrt(current-activation)
        for f in case['frames']:
            duration=f['end']-f['begin'];width=f['upper1'][domain]-f['upper0'][domain]
            for x,w in case['nodes']:
                u=(x+1)/2;deficit=(ts-f['theta0'])+((ts-f['theta1'])-(ts-f['theta0']))*(1-u*u)
                value+=factor*width*w*u*smax*(deficit/(ts-tr))**alpha*math.sqrt(current-f['end']+duration*u*u)
    return value


def build(opt):
    folder=Path(RES[opt]['path'])/'worker-science03-history-reference';folder.mkdir(exist_ok=True)
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(folder),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    outputs={}
    for kind,sources in (('native',[REPO/'src/runtime/mod_macropore_continuation_state.f90',
            REPO/'src/process/macropore/mod_macropore_material_reference.f90',COMPONENT,HERE/'science03_history_reference_probe.f90']),
            ('oracle',[HERE/'science03_reference_gauss.f90',HERE/'science03_history_reference_oracle.f90'])):
        exe=folder/(kind+'.exe');r=command([COMPILER,*flags,*sources,'-o',exe],folder)
        outputs[kind]=dict(recipe=r,source_sha256={str(p.relative_to(REPO)):sha(p) for p in sources},executable=str(exe))
        (RAW/(opt+'-build.json')).write_text(json.dumps(dict(compiler_sha256=sha(COMPILER),outputs=outputs),indent=2)+'\n')
        assert r['returncode']==0,r;outputs[kind]['executable_sha256']=sha(exe)
    (RAW/(opt+'-build.json')).write_text(json.dumps(dict(compiler_sha256=sha(COMPILER),outputs=outputs),indent=2)+'\n')


def child(opt,label):
    begin=time.monotonic();case=static(opt,int(label)) if label.isdigit() else dynamic(opt,label=='dynamic-growing')
    path=RAW/(opt+'-'+label+'-input.txt');write(path,case)
    outputs=load(RAW/(opt+'-build.json'))['outputs'];runs={}
    for kind,row in outputs.items():
        assert sha(row['executable'])==row['executable_sha256']
        r=command([row['executable'],path],RAW);runs[kind]=r
        (RAW/(opt+'-'+label+'-'+kind+'.json')).write_text(json.dumps(r,indent=2)+'\n');assert r['returncode']==0,r
    lines=runs['native']['stdout'].splitlines();control=lines[-1].split()
    assert control[0]=='HISTORY_REFERENCE_CONTROLS' and int(control[1])==4
    assert int(control[2])<=20000 and int(control[4])==int(control[3])+1
    answers=[];maximum=D(0)
    for line,ref in zip(lines[:-1],runs['oracle']['stdout'].splitlines()):
        a=line.split();b=ref.split();i,work,source,geometry,constant=map(int,a[:5]);query,value,bound=map(D,a[5:])
        q32,q64=map(D,b[1:3]);assert int(b[-1])<=20000
        error=abs(value-q64);assert error<=bound and bound<=D('2.000000000000001e-15'),(label,i,value,bound,q64)
        old=None
        if label.isdigit():
            old=D.from_float(case['provenance']['retained_python_values'][i-1]);assert abs(value-old)<D('2e-20')
        maximum=max(maximum,error)
        answers.append(dict(query=str(query),value=str(value),allowance=str(bound),work=work,source_queries=source,
            geometry_queries=geometry,constant_geometry=bool(constant),exact_real128=str(q64),reference32=str(q32),
            difference=str(value-q64),retained_python_value=str(old) if old is not None else None))
    assert len(answers)==len(case['queries'])
    wrong=None;wrong_difference=None
    if not label.isdigit():
        wrong=wrong_endpoint_wall(case);wrong_difference=abs(D.from_float(wrong)-D(answers[0]['value']))
        assert wrong_difference>D('1e-10')
    result=dict(status='NATIVE_CHRONOLOGICAL_COMMON_REFERENCE_AND_ACTUAL_BIRTH_QUERIES_PASSED',optimization=opt,
        source_label=label,seconds=time.monotonic()-begin,input_sha256=sha(path),provenance=case['provenance'],answers=answers,
        maximum_absolute_reference_error=str(maximum),total_native_work=int(control[2]),
        wrong_endpoint_wall_reference=wrong,wrong_endpoint_wall_difference=str(wrong_difference),
        partial_refusal=dict(cap=int(control[3]),work=int(control[4]),reference_unpublished=True),
        cache_perturbation_ignored=True,foreign_rule_and_drying_refused=True,direct_retry_exact=True,
        runner_sha256=sha(__file__),original_periods_launched=0,original_day66_root='UNKNOWN',full_macro_goal_achieved=False)
    (RAW/(opt+'-'+label+'-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','optimization','source_label','seconds','maximum_absolute_reference_error','total_native_work')}))


if __name__=='__main__':
    if len(sys.argv)==3:
        with localcontext() as context:context.prec=70;child(*sys.argv[1:])
    else:
        for opt in ('O0','O2'):build(opt)
        for label in ('8','16','32','dynamic-held','dynamic-growing'):
            for opt in ('O0','O2'):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,label],capture_output=True,text=True,timeout=20)
                (RAW/(opt+'-'+label+'-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,
                    stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
