"""One fixed two-cell native material-coupling discriminator, O0/O2/source8/16/32."""
from decimal import Decimal as D,localcontext
import importlib.util
import json
import re
import shutil
from pathlib import Path
import subprocess
import sys
import time
from run_science03 import REPO,COMPILER,command,sha
from run_science03_geometry import RES
from run_science03_history_reference import static
from run_science03_material_candidate import RAW as PREVIOUS
from audit_science03_active_reference_error import gauss

RAW=PREVIOUS.parent/'runtime-material-native';RAW.mkdir(exist_ok=True)
HERE=Path(__file__).parent


def load(p):return json.loads(Path(p).read_text())


def prepare_cache(opt):
    import run_science03_supported_geometry_regression as g
    g.RAW=RAW/'default-cache';g.RAW.mkdir(exist_ok=True)
    begin=time.monotonic();g.child(opt)
    meta=load(g.RAW/(opt+'-regression-result.json'))
    folder=Path(meta['executable']).parent
    sources={Path(k).as_posix():v for k,v in meta['source_sha256'].items()}
    records={}
    for label,digest in sources.items():
        src=REPO/label;obj=folder/(src.stem+'.o')
        names=re.findall(r'^\s*module\s+(?!procedure\b)([a-z]\w*)',src.read_text(),re.I|re.M)
        if not names:continue
        assert sha(src)==digest
        records[label]=dict(source_sha256=digest,object=str(obj),object_sha256=sha(obj),
            modules={str(folder/(name.lower()+'.mod')):sha(folder/(name.lower()+'.mod')) for name in names},
            dependency_source_sha256=sources)
    receipt=dict(compiler_sha256=meta['compiler_sha256'],sources=records,seconds=time.monotonic()-begin,
        provenance='Fresh complete existing default regression. Object and module bytes are captured immediately after successful compile/link/run; source closure and toolchain must still match before reuse.')
    (g.RAW/(opt+'-object-cache.json')).write_text(json.dumps(receipt,indent=2)+'\n')
    prepare_native_cache(opt)


def prepare_native_cache(opt):
    spec=importlib.util.spec_from_file_location('native_cache_dependencies',REPO/'tests/support/augment_bartholomeus_backend_sources.py')
    dep=importlib.util.module_from_spec(spec);spec.loader.exec_module(dep)
    dep.USE_RE=re.compile(dep.USE_RE.pattern.replace(r'use\s*',r'use\b\s*'),dep.USE_RE.flags)
    test=HERE/'science03_provider_failure_probe.f90';stub=REPO/'tests/fsi/fsi04_real_headcalc_stubs.f90'
    ordered,_=dep.strict_closure(REPO,[test.relative_to(REPO).as_posix()],
        [stub.relative_to(REPO).as_posix(),test.relative_to(REPO).as_posix()])
    sources=list(ordered[:-1])+[REPO/'src/legacy/b1_10_port/headcalc.f90',test]
    folder=Path(RES[opt]['path'])/'worker-science03-runtime-native-cache';folder.mkdir(exist_ok=True)
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(folder),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    recipes=[command([COMPILER,*flags,'-c',*sources],folder)]
    assert recipes[-1]['returncode']==0,recipes[-1]
    objects=[folder/(p.stem+'.o') for p in sources];exe=folder/'native-cache.exe'
    recipes.append(command([COMPILER,'-'+opt,*objects,'-o',exe],folder));assert recipes[-1]['returncode']==0,recipes[-1]
    native=command([exe],folder);assert native['returncode']==0 and 'NATIVE_PROVIDER_FAILURE_PASS' in native['stdout'],native
    all_sources={p.relative_to(REPO).as_posix():sha(p) for p in sources};records={}
    for src,obj in zip(sources,objects):
        if re.search(r'^\s*program\b',src.read_text(),re.I|re.M):continue
        names=dep.MODULE_RE.findall(src.read_text());label=src.relative_to(REPO).as_posix()
        records[label]=dict(source_sha256=sha(src),object=str(obj),object_sha256=sha(obj),
            modules={str(folder/(name.lower()+'.mod')):sha(folder/(name.lower()+'.mod')) for name in names},
            dependency_source_sha256=all_sources)
    receipt=dict(compiler_sha256=sha(COMPILER),sources=records,recipes=recipes,native=native,executable=str(exe),
        executable_sha256=sha(exe),source_sha256=all_sources,seconds=sum(r['seconds'] for r in recipes)+native['seconds'],
        provenance='Fresh real native Richards provider-failure regression; actual core objects/modules are retained and hash-bound. Each independent validation route remains below20seconds. Not a split model proposal.')
    (RAW/'default-cache'/(opt+'-native-cache.json')).write_text(json.dumps(receipt,indent=2)+'\n')


def build(opt):
    spec=importlib.util.spec_from_file_location('pooled_dependencies',REPO/'tests/support/augment_bartholomeus_backend_sources.py')
    dep=importlib.util.module_from_spec(spec);spec.loader.exec_module(dep)
    # Require the USE token boundary; the existing parser otherwise reads
    # local assignments to used as a USE of module d.
    dep.USE_RE=re.compile(dep.USE_RE.pattern.replace(r"use\s*",r"use\b\s*"),dep.USE_RE.flags)
    test=HERE/'science03_runtime_material_probe.f90';stub=REPO/'tests/fsi/fsi04_real_headcalc_stubs.f90'
    ordered,_=dep.strict_closure(REPO,[test.relative_to(REPO).as_posix()],
        [stub.relative_to(REPO).as_posix(),test.relative_to(REPO).as_posix()])
    sources=list(ordered[:-1])+[REPO/'src/legacy/b1_10_port/headcalc.f90',test]
    folder=Path(RES[opt]['path'])/'worker-science03-runtime-material';folder.mkdir(exist_ok=True)
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(folder),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    cache=load(RAW/'default-cache'/(opt+'-object-cache.json'))
    assert cache['compiler_sha256']==sha(COMPILER)
    cached=[];compiled=[]
    cached_sources={Path(k).as_posix():v for k,v in cache['sources'].items()}
    native_cache=load(RAW/'default-cache'/(opt+'-native-cache.json'))
    assert native_cache['compiler_sha256']==sha(COMPILER)
    cached_sources.update({Path(k).as_posix():v for k,v in native_cache['sources'].items()})
    for src in sources:
        label=src.relative_to(REPO).as_posix();entry=cached_sources.get(label)
        if entry and entry['source_sha256']==sha(src):
            for path,digest in entry['dependency_source_sha256'].items():assert sha(REPO/path)==digest
            assert sha(entry['object'])==entry['object_sha256']
            for path,digest in entry['modules'].items():
                assert sha(path)==digest;shutil.copyfile(path,folder/Path(path).name)
            cached.append(entry)
        else:compiled.append(src)
    exe=folder/'native.exe';r=command([COMPILER,*flags,*compiled,*[e['object'] for e in cached],'-o',exe],folder)
    b=dict(recipe=r,compiler_sha256=sha(COMPILER),source_sha256={str(p.relative_to(REPO)):sha(p) for p in sources},
        executable=str(exe))
    b['reused_objects']=cached
    b['freshly_compiled_sources']=[str(p.relative_to(REPO)) for p in compiled]
    (RAW/(opt+'-build.json')).write_text(json.dumps(b,indent=2)+'\n');assert r['returncode']==0,r
    b['executable_sha256']=sha(exe);(RAW/(opt+'-build.json')).write_text(json.dumps(b,indent=2)+'\n')
    oracle=folder/'oracle.exe';sources=[HERE/'science03_reference_gauss.f90',HERE/'science03_growing_exchange_oracle.f90']
    r=command([COMPILER,*flags,*sources,'-o',oracle],folder)
    b=dict(recipe=r,compiler_sha256=sha(COMPILER),source_sha256={str(p.relative_to(REPO)):sha(p) for p in sources},
        executable=str(oracle))
    (RAW/(opt+'-oracle-build.json')).write_text(json.dumps(b,indent=2)+'\n');assert r['returncode']==0,r
    b['executable_sha256']=sha(oracle);(RAW/(opt+'-oracle-build.json')).write_text(json.dumps(b,indent=2)+'\n')


def child(opt,ns):
    start=time.monotonic();ns=int(ns);fixture=static(opt,ns)
    folder=RAW/(opt+'-source'+str(ns));folder.mkdir(exist_ok=True)
    path=RAW/(opt+f'-source{ns}-input.txt')
    rows=[str(ns)]+[' '.join(str(D.from_float(v)) for v in row) for row in fixture['nodes']]
    rows+=['24']+[' '.join(str(D.from_float(v)) for v in row) for row in gauss(24)]
    path.write_text('\n'.join(rows)+'\n')
    b=load(RAW/(opt+'-build.json'));assert sha(b['executable'])==b['executable_sha256']
    r=command([b['executable'],path,folder],RAW)
    (RAW/(opt+f'-source{ns}-native.json')).write_text(json.dumps(r,indent=2)+'\n')
    assert r['returncode']==0,r
    lines=r['stdout'].splitlines();a=lines[0].split();assert a[0]=='POOLED_MATERIAL_PASS'
    work,rates,jacobians,evaluations=map(int,a[1:5]);values=list(map(D,a[5:]));assert len(values)==5
    assert work<=20000 and all(abs(v)<D('2e-15') for v in values[:3])
    state=list(map(D,lines[1].split()[1:]));assert len(state)==8
    controls=lines[2].split();assert controls[0]=='POOLED_CONTROLS' and int(controls[1])==work-1
    assert int(controls[2])==3 and int(controls[3])>0 and int(controls[4])<=20000
    stage=lines[3].split();assert stage[0]=='POOLED_REFUSAL_STAGE'
    follow=lines[4].split();assert follow[0]=='POOLED_CONTINUATION' and int(follow[1])<=20000
    assert all(abs(D(v))<D('2e-15') for v in follow[6:])
    follow_state=list(map(D,lines[5].split()[1:]));assert len(follow_state)==8
    medium=lines[6].split();assert medium[0]=='RUNTIME_MEDIUM_STEP' and int(medium[4])>0
    if medium[1]=='T':
        assert medium[3]=='none' and max(abs(D(v)) for v in medium[5:9])<D('2e-15')
    else:
        assert medium[3]=='native-final-mass-or-precision-gate' and D(medium[8])>D('2e-15')
    qb=load(RAW/(opt+'-oracle-build.json'));assert sha(qb['executable'])==qb['executable_sha256']
    references=[]
    for node in (1,2):
        recipe=folder/f'node{node}.txt';reference=command([qb['executable'],recipe],RAW)
        (RAW/(opt+f'-source{ns}-node{node}-oracle.json')).write_text(json.dumps(reference,indent=2)+'\n')
        assert reference['returncode']==0,reference
        tokens=reference['stdout'].split();assert len(tokens)==10
        references.append(dict(node=node,work=int(tokens[0]),recipe_sha256=sha(recipe),values=tokens[2:]))
        assert abs(state[5+node]-D(tokens[2]))<D('2e-15')
    binary=lambda value:D.from_float(float(value))
    head=list(map(binary,state[:2]));theta=list(map(binary,state[2:4]));water=list(map(binary,state[4:6]))
    flux=[D(v['values'][5]) for v in references];dt=D.from_float(1e-6);F=D.from_float(.95)
    face=F*(head[0]-head[1]+1)
    mr=[F*(theta[i]-D.from_float(.404))-dt*((-face if i==0 else face)+flux[i]) for i in range(2)]
    wr=(water[0]-D.from_float(.02))+(water[1]-D.from_float(.05))-dt*(1-sum(flux))
    assert max(map(abs,[*mr,wr]))<D('2e-15')
    follow_references=[]
    for node in (1,2):
        recipe=folder/f'follow-node{node}.txt';reference=command([qb['executable'],recipe],RAW)
        (RAW/(opt+f'-source{ns}-follow-node{node}-oracle.json')).write_text(json.dumps(reference,indent=2)+'\n')
        assert reference['returncode']==0,reference
        tokens=reference['stdout'].split();assert len(tokens)==10
        follow_references.append(dict(node=node,work=int(tokens[0]),recipe_sha256=sha(recipe),values=tokens[2:]))
        assert abs(follow_state[5+node]-D(tokens[2]))<D('2e-15')
    head2=list(map(binary,follow_state[:2]));theta2=list(map(binary,follow_state[2:4]));water2=list(map(binary,follow_state[4:6]))
    flux2=[D(v['values'][5]) for v in follow_references];face2=F*(head2[0]-head2[1]+1)
    mr2=[F*(theta2[i]-theta[i])-dt*((-face2 if i==0 else face2)+flux2[i]) for i in range(2)]
    wr2=sum(water2[i]-water[i] for i in range(2))-dt*(1-sum(flux2))
    assert max(map(abs,[*mr2,wr2]))<D('2e-15')
    medium_state=list(map(D,lines[7].split()[1:]));assert len(medium_state)==8 and medium[1]=='T'
    medium_references=[]
    for node in (1,2):
        recipe=folder/f'medium-node{node}.txt';reference=command([qb['executable'],recipe],RAW)
        (RAW/(opt+f'-source{ns}-medium-node{node}-oracle.json')).write_text(json.dumps(reference,indent=2)+'\n')
        assert reference['returncode']==0,reference
        tokens=reference['stdout'].split();assert len(tokens)==10
        medium_references.append(dict(node=node,work=int(tokens[0]),recipe_sha256=sha(recipe),values=tokens[2:]))
        assert abs(medium_state[5+node]-D(tokens[2]))<D('2e-15')
    hm=list(map(binary,medium_state[:2]));tm=list(map(binary,medium_state[2:4]));wm=list(map(binary,medium_state[4:6]))
    jm=[D(v['values'][5]) for v in medium_references];dm=D.from_float(.001);fm=F*(hm[0]-hm[1]+1)
    mrm=[F*(tm[i]-D.from_float(.404))-dm*((-fm if i==0 else fm)+jm[i]) for i in range(2)]
    wrm=(wm[0]-D.from_float(.02))+(wm[1]-D.from_float(.05))-dm*(1-sum(jm))
    assert max(map(abs,[*mrm,wrm]))<D('2e-15')
    elastic=lines[8].split();assert elastic[0]=='RUNTIME_ELASTIC_STORAGE'
    assert int(elastic[1])<=20000 and abs(D(elastic[2]))<D('2e-14')
    result=dict(status='EXISTING_MACRO_RUNTIME_OWNED_MATERIAL_SOLVE_TRACE_AND_RETRY_PASSED',
        optimization=opt,source_order=ns,work_used=work,rate_calls=rates,jacobian_calls=jacobians,source_evaluations=evaluations,
        values=list(map(str,values)),state=list(map(str,state)),input_sha256=sha(path),seconds=time.monotonic()-start,
        runner_sha256=sha(__file__),source_rule_checkpoint=fixture['provenance'],references=references,
        independent_real128_matrix_residuals=list(map(str,mr)),independent_real128_macro_residual=str(wr),
        controls=controls[1:],refusal_stage=stage[1],continuation=follow[1:],medium=medium[1:],
        continuation_state=list(map(str,follow_state)),continuation_references=follow_references,
        continuation_real128_matrix_residuals=list(map(str,mr2)),continuation_real128_macro_residual=str(wr2),
        medium_state=list(map(str,medium_state)),medium_references=medium_references,
        medium_real128_matrix_residuals=list(map(str,mrm)),medium_real128_macro_residual=str(wrm),
        elastic_storage_control=elastic[1:],
        scope='Declared two-cell linear hydraulics, standard single pooled macro domain with original max/sorptivity law and actual raw chronological source rule. Not an original field context.',
        original_periods_launched=0,original_day66_root='UNKNOWN',whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/(opt+f'-source{ns}-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ('status','optimization','source_order','work_used','rate_calls','jacobian_calls','values','independent_real128_matrix_residuals','independent_real128_macro_residual')}))


if __name__=='__main__':
    if len(sys.argv)==3:
        with localcontext() as context:context.prec=70;child(*sys.argv[1:])
    else:
        for opt in ('O0','O2'):prepare_cache(opt);build(opt)
        for ns in (8,16,32):
            for opt in ('O0','O2'):
                begin=time.monotonic();r=subprocess.run([sys.executable,'-B',__file__,opt,str(ns)],capture_output=True,text=True,timeout=20)
                (RAW/(opt+f'-source{ns}-route.json')).write_text(json.dumps(dict(returncode=r.returncode,stdout=r.stdout,
                    stderr=r.stderr,seconds=time.monotonic()-begin),indent=2)+'\n')
                print(r.stdout or r.stderr,flush=True);assert r.returncode==0
