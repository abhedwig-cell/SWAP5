"""Fresh FMR dependency preparation, then separately bounded native routes.

Each model route has a hard 20 second timeout. Cold dependency compilation
is separately recorded preparation, not a claim of a sub-20s build. The large
FMR orchestration module has a bounded 60 second compiler-preparation timeout.
No old objects with an unverified public-type ABI are imported.
"""
import importlib.util
import json
import re
import sys
from pathlib import Path
from run_science03 import REPO, COMPILER, command, sha
from run_science03_geometry import RES
from run_science03_material_candidate import RAW as PREVIOUS

RAW=PREVIOUS.parent/'fmr-owned-material'
RAW.mkdir(exist_ok=True)
HERE=Path(__file__).parent

def prepare(opt):
    spec=importlib.util.spec_from_file_location('fmr_dependencies',REPO/'tests/support/augment_bartholomeus_backend_sources.py')
    dep=importlib.util.module_from_spec(spec);spec.loader.exec_module(dep)
    dep.USE_RE=re.compile(dep.USE_RE.pattern.replace(r'use\s*',r'use\b\s*'),dep.USE_RE.flags)
    seed=HERE/'science03_fmr_material_probe.f90'
    stub=HERE/'science03_fmr_material_stubs.f90'
    ordered,_=dep.strict_closure(REPO,[seed.relative_to(REPO).as_posix()],
        [stub.relative_to(REPO).as_posix(),seed.relative_to(REPO).as_posix()])
    sources=list(ordered[:-1])+[REPO/'src/legacy/b1_10_port/headcalc.f90',seed]
    folder=Path(RES[opt]['path'])/'worker-science03-fmr-owned';folder.mkdir(exist_ok=True)
    flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-I'+str(folder),'-J'+str(folder)]
    if opt=='O0':flags+=['-fcheck=all','-ffpe-trap=invalid,zero,overflow','-g']
    receipt=RAW/(opt+'-dependency-build.json')
    previous=json.loads(receipt.read_text()) if receipt.exists() else {}
    records=[];valid_prefix=True
    old={e['source']:e for e in previous.get('objects',[])}
    for i,src in enumerate(sources):
        label=src.relative_to(REPO).as_posix();obj=folder/(src.stem+'.o')
        effective_flags=flags
        compile_timeout=60 if src.name=='mod_fmr_serialized_reference_backend.f90' else 20
        names=dep.MODULE_RE.findall(src.read_text())
        entry=old.get(label)
        reuse=bool(valid_prefix and entry and entry['source_sha256']==sha(src)
            and entry['compiler_sha256']==sha(COMPILER) and entry['flags']==effective_flags
            and obj.exists() and sha(obj)==entry['object_sha256']
            and all(Path(p).exists() and sha(p)==h for p,h in entry['modules'].items()))
        if not reuse:
            valid_prefix=False
            digest_before=sha(src)
            try:
                recipe=command([COMPILER,*effective_flags,'-c',src,'-o',obj],folder,timeout=compile_timeout)
            except Exception as failure:
                (RAW/(opt+'-dependency-timeout.json')).write_text(json.dumps(dict(source=label,
                    source_sha256=digest_before,flags=effective_flags,timeout=compile_timeout,error=str(failure),admitted=False),indent=2)+'\n')
                raise
            assert sha(src)==digest_before,'Source changed during compilation'
            if recipe['returncode']:
                (RAW/(opt+'-dependency-failure.json')).write_text(json.dumps(dict(source=label,recipe=recipe),indent=2)+'\n')
                raise RuntimeError(recipe['stderr'])
            entry=dict(source=label,source_sha256=sha(src),compiler_sha256=sha(COMPILER),flags=effective_flags,
                object=str(obj),object_sha256=sha(obj),recipe=recipe,
                compiler_preparation_timeout_seconds=compile_timeout,
                modules={str(folder/(name.lower()+'.mod')):sha(folder/(name.lower()+'.mod')) for name in names})
        records.append(entry)
        receipt.write_text(json.dumps(dict(objects=records,complete=False,scope='Fresh serial FMR closure; compiler preparation separately bounded/recorded; model routes remain20seconds and material work20000.'),indent=2)+'\n')
        print(opt,i+1,len(sources),'reused' if reuse else 'compiled',label,flush=True)
    receipt.write_text(json.dumps(dict(objects=records,complete=True,scope='Fresh serial FMR closure, not parallel/native-process restart admission.'),indent=2)+'\n')

def route(opt):
    from science03_original_soil import Soil
    from run_science03_history_reference import static
    from audit_science03_active_reference_error import gauss
    from decimal import Decimal as D
    receipt=json.loads((RAW/(opt+'-dependency-build.json')).read_text())
    assert receipt['complete']
    entries=receipt['objects'];folder=Path(entries[0]['object']).parent
    for e in entries:
        assert sha(REPO/e['source'])==e['source_sha256']
        assert sha(e['object'])==e['object_sha256']
        for path,digest in e['modules'].items():assert sha(path)==digest
    exe=folder/'fmr-material.exe'
    r=command([COMPILER,*entries[0]['flags'],*[e['object'] for e in entries],'-o',exe],folder)
    (RAW/(opt+'-link.json')).write_text(json.dumps(r,indent=2)+'\n')
    assert r['returncode']==0,r
    soil=Soil(json.loads((PREVIOUS.parent/'stable-retention-fit'/(opt+'-build.json')).read_text()),1)
    fixture=static(opt,8);path=RAW/(opt+'-fmr-input.txt')
    text=lambda vals:' '.join(str(D.from_float(float(v))) for v in vals)
    rows=[text(soil.coefficients()),'8']+[text(row) for row in fixture['nodes']]
    rows+=['24']+[text(row) for row in gauss(24)]
    path.write_text('\n'.join(rows)+'\n')
    native=command([exe,path],folder)
    result=dict(native=native,executable=str(exe),executable_sha256=sha(exe),input_sha256=sha(path),
        source_sha256={e['source']:e['source_sha256'] for e in entries})
    (RAW/(opt+'-fmr-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(native['stdout'],native['stderr'],flush=True)
    assert native['returncode']==0 and 'FMR_MATERIAL_PASS' in native['stdout'],native

def audit(opt):
    from decimal import Decimal as D, localcontext
    native=json.loads((RAW/(opt+'-fmr-result.json')).read_text())
    assert native['native']['returncode']==0
    lines=native['native']['stdout'].splitlines()
    binary=lambda s:D.from_float(float(s))
    frames={1:[],2:[]}
    for line in lines:
        a=line.split()
        if a and a[0]=='FMR_FRAME':frames[int(a[2])].append(list(map(binary,a[3:])))
    a,ab=next(list(map(binary,l.split()[1:])) for l in lines if l.startswith('FMR_NATIVE_COEFF'))
    final=next(list(map(binary,l.split()[1:])) for l in lines if l.startswith('FMR_MATERIAL_STATE'))
    receipt=json.loads((RAW/(opt+'-dependency-build.json')).read_text());folder=Path(receipt['objects'][0]['object']).parent
    sources=[HERE/'science03_reference_gauss.f90',HERE/'science03_growing_exchange_oracle.f90']
    exe=folder/'fmr-oracle.exe'
    build=command([COMPILER,'-'+opt,'-ffree-line-length-none',*sources,'-o',exe],folder)
    assert build['returncode']==0,build
    (RAW/(opt+'-oracle-build.json')).write_text(json.dumps(dict(recipe=build,executable=str(exe),
        executable_sha256=sha(exe),source_sha256={p.relative_to(REPO).as_posix():sha(p) for p in sources}),indent=2)+'\n')
    fixture=(RAW/(opt+'-fmr-input.txt')).read_text().splitlines();quadrature=fixture[2:10];flux_rule=fixture[11:]
    rows=[]
    with localcontext() as context:
        context.prec=75
        F=binary(.95);ts=binary(.405);tr=binary(.055);diam=D(10);smax=binary(2.129973435840454);alpha=binary(.7873493975544719)
        for step in range(1,len(frames[1])):
            ends=[frames[node][step][3] for node in (1,2)]
            inverse=[-(ts-t)/(ab+a*(ts-t)) for t in ends]
            # Native theta is rounded to binary64. The inferred heads are
            # independently reconstructed from the frozen rational wet law;
            # round them once to the oracle's explicit binary64 input ABI.
            heads=list(map(binary,inverse));face=F*(heads[0]-heads[1]+1)
            currents=[];rates=[];references=[];recipes=[];runs=[]
            for node in (1,2):
                f=frames[node][step];begin,end,t0,t1,C0,C1,w0,w1=f;duration=end-begin
                hp=frames[1][step][7]+(1 if node==2 else 0)
                text=lambda xs:' '.join(str(v) for v in xs)
                data=[f'1 {step+1} 8 1',text([end,0,0,1,diam,F,ts,tr,smax,alpha,binary(2e-15)]),'1',*quadrature]
                for past in frames[node][:step+1]:data.extend([text(past[:4]),text(past[4:])])
                data += [str(end),text([heads[node-1],hp,1,binary(1.5),binary(.33),C1*w1,F*t1,F*t0,C0*w0,0,0,duration]),'24',*flux_rule]
                path=RAW/f'{opt}-half{step}-node{node}-oracle-input.txt';path.write_text('\n'.join(data)+'\n')
                run=command([exe,path],folder);runs.append(run)
                (RAW/f'{opt}-half{step}-node{node}-oracle.json').write_text(json.dumps(run,indent=2)+'\n')
                assert run['returncode']==0,run
                tokens=run['stdout'].split();assert int(tokens[0])<=20000
                values=list(map(D,tokens[2:]));rates.append(values[5]);references.append(values[0])
                currents.append(f);recipes.append(dict(path=str(path),sha256=sha(path)))
            duration=currents[0][1]-currents[0][0]
            matrix=[F*(f[3]-f[2])-duration*((-face if i==0 else face)+rates[i]) for i,f in enumerate(currents)]
            macro=sum(f[5]*f[7]-f[4]*f[6] for f in currents)-duration*(1-sum(rates))
            # This allowance covers inverse heads reconstructed from rounded
            # theta, not a formal IEEE or universal quadrature certificate.
            assert max(map(abs,[*matrix,macro]))<D('2e-15'),(step,matrix,macro)
            if step==len(frames[1])-1:
                assert max(abs(references[i]-final[6+i]) for i in range(2))<D('2e-15')
            rows.append(dict(half_step=step,matrix_residuals_cm=list(map(str,matrix)),macro_residual_cm=str(macro),
                rates=list(map(str,rates)),references=list(map(str,references)),recipes=recipes,
                independent_route_seconds=sum(r['seconds'] for r in runs)))
    result=dict(status='INDEPENDENT_REAL128_POINTWISE_MAX_AND_RECONSTRUCTED_NATIVE_WET_LAW_CELL_BALANCES_PASSED',
        source_order=8,steps=rows,original_periods_launched=0,whole_scientific_route='C',full_macro_goal_achieved=False)
    (RAW/(opt+'-independent-result.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)

def negative(opt):
    receipt=json.loads((RAW/(opt+'-dependency-build.json')).read_text());assert receipt['complete']
    entries=receipt['objects'];folder=Path(entries[0]['object']).parent
    case=folder/'negative-old-bound';case.mkdir(exist_ok=True)
    label='src/process/macropore/mod_macropore_growing_history_exchange.f90'
    text=(REPO/label).read_text()
    assert text.count('if(result%old_darcy_margin<=0)then')==1
    source=case/'negative_growing_history_exchange.f90'
    source.write_text(text.replace('if(result%old_darcy_margin<=0)then','if(.false.)then',1))
    obj=case/'negative.o';exe=case/'negative.exe'
    flags=[f for f in entries[0]['flags'] if not f.startswith('-J')]+['-J'+str(case)]
    build=command([COMPILER,*flags,'-c',source,'-o',obj],case);assert build['returncode']==0,build
    objects=[]
    for e in entries:
        assert sha(e['object'])==e['object_sha256']
        objects.append(obj if e['source']==label else Path(e['object']))
    link=command([COMPILER,'-'+opt,*objects,'-o',exe],case);assert link['returncode']==0,link
    path=RAW/(opt+'-fmr-input.txt');run=command([exe,path],case)
    assert run['returncode']!=0 and 'FMR_MATERIAL_FAIL trial completed' in run['stdout'],run
    assert 'growing-young-derivative-bound' in run['stdout'],run
    result=dict(status='EXPECTED_COARSE_OLD_BOUND_REFUSAL_WITH_IDENTICAL_POINT_LAW_AND_FMR_INPUT',
        mutation='Disable only optional per-birth-frame proof refinement; no point flux, state, tolerance or budget changes.',
        source=str(source),source_sha256=sha(source),original_source_sha256=sha(REPO/label),
        build=build,link=link,native=run,executable=str(exe),executable_sha256=sha(exe),
        input_sha256=sha(path),independent_model_route_limit_seconds=20)
    (RAW/(opt+'-negative-old-bound.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'],run['seconds'],flush=True)

if __name__=='__main__':
    action=sys.argv[2] if len(sys.argv)>2 else 'prepare'
    dict(prepare=prepare,route=route,audit=audit,negative=negative)[action](sys.argv[1])
