"""Affected thermal-inertia caller; reuse the live controlled117/19 products."""
import argparse,json,math,os,struct,subprocess
from decimal import Decimal as D,localcontext
from pathlib import Path
from tests.nomacro_science71.git_bytes import git,H
R=Path(__file__).resolve().parents[2]

def run(work,raw,opt):
    assert not git('status','--porcelain');actor=git('rev-parse','HEAD').decode().strip()
    core=work/f'science117-finite-tissue-{opt}-v1';cache=work/'science117-retained-canopy-types-v1'
    out=work/f'science117-relaxation-{opt}-v1';assert not list(out.iterdir())
    prior=json.loads((raw/('EXECUTION_'+opt+'117.json')).read_bytes());assert prior['opt']==opt
    assert prior['status']=='ACTUAL_NEW_FINITE_TISSUE117_COMPONENT_AND_AFFECTED_PHYSICAL_CALLER_RETURNED'
    assert H(Path(prior['events'][2]['argv'][0]).read_bytes())==prior['actual_executable_sha256']
    source='src/process/mod_finite_canopy_tissue117.f90'
    assert git('cat-file','blob',prior['actual_source']+':'+source)==git('cat-file','blob','HEAD:'+source)
    assert H((R/source).read_bytes())==prior['source_sha256'][source]
    for path,sha in prior['unchanged_inputs_sha256'].items():assert H(Path(path).read_bytes())==sha
    fc=Path(prior['compiler']['path']);assert H(fc.read_bytes())==prior['compiler']['sha256']
    inputs=[core/'mod_finite_canopy_tissue117.o',cache/opt/'mod_dry_canopy_energy19.o']
    modules=[core/'mod_finite_canopy_tissue117.mod',cache/opt/'mod_dry_canopy_energy19.mod']
    measured={str(p):H(p.read_bytes()) for p in inputs+modules}
    flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all','-march=x86-64','-mtune=generic']
    assert prior['events'][0]['argv'][1:1+len(flags)]==flags
    src=R/'tests/nomacro_science117/relaxation.f90';fixture=R/'tests/nomacro_science117/RELAXATION_FIXTURE.json'
    fixture_sha=H(fixture.read_bytes().replace(b'\r\n',b'\n'));assert fixture_sha.encode() in src.read_bytes()
    exe=out/('relaxation117.exe' if os.name=='nt' else 'relaxation117')
    commands=[[str(fc),*flags,'-I',str(core),'-I',str(cache/opt),'-J',str(out),'-c',str(src)],
              [str(fc),*flags,str(out/'relaxation.o'),*[str(p) for p in inputs],'-o',str(exe)],[str(exe)]]
    q=dict(status='BEFORE_REUSED117_COMPONENT_RELAXATION_CALLER',actual_source=actor,opt=opt,
           actual_component_producer=prior['actual_source'],actual_component_generation_event=prior['events'][0],
           actual_component_original_trial_executable_sha256=prior['actual_executable_sha256'],
           source_sha256=H(src.read_bytes()),fixture_sha256=fixture_sha,compiler=prior['compiler'],
           prelink_reused_object_module_sha256=measured,object_hash_measurement_role='Measured before this link inside the same controlled local qualification execution; not claimed as an older generation-time digest.',
           events=[],physical_component_recompiled=False,legacy_physics_recompiled=False,whole_crop_energy_qualified=False)
    def save():(raw/('RELAXATION_EXECUTION_'+opt+'117.json')).write_text(json.dumps(q,indent=2)+'\n')
    save()
    for i,argv in enumerate(commands):
        event=dict(argv=argv,status='BEFORE_CHILD');q['events'].append(event);save()
        if i==1:event['actual_link_input_sha256']={str(p):H(p.read_bytes()) for p in [out/'relaxation.o',*inputs]};save()
        with (raw/(opt+f'-relaxation-{i}.stdout')).open('wb') as stdout,(raw/(opt+f'-relaxation-{i}.stderr')).open('wb') as stderr:
            p=subprocess.Popen(argv,cwd=out,stdout=stdout,stderr=stderr);event['pid']=p.pid;save();code=p.wait(timeout=120 if i<2 else 20)
        event.update(status='CHILD_RETURNED',returncode=code);save();assert code==0,(i,code)
        if i==1:q['actual_executable_sha256']=H(exe.read_bytes());save()
    assert all(H(Path(p).read_bytes())==sha for p,sha in measured.items())
    q.update(status='ACTUAL_REUSED117_COMPONENT_THERMAL_RELAXATION_CALLER_RETURNED',neutral_units_compiled=1,actual_links=1,physical_caller_processes=1,original_model_periods_reexecuted=0);save();print(json.dumps({k:q[k] for k in ['status','opt','neutral_units_compiled','physical_component_recompiled']}))

def read(raw,opt):
    with localcontext() as ctx:
        ctx.prec=100
        return _read(raw,opt)

def _read(raw,opt):
    lines=iter((raw/(opt+'-relaxation-2.stdout')).read_text().splitlines());rows={n:[] for n in [16,32,64]};massless={}
    net={n:D(0) for n in rows};last={n:10. for n in rows};bound={n:D(0) for n in rows};maximum=D(0);max_prefix=D(0)
    ex=D.from_float
    for line in lines:
        h=line.split();assert h[0] in ('RELAX117','MASSLESS117');n=int(h[1]);assert n in rows
        if h[0]=='MASSLESS117':assert n not in massless and float(h[2])==20.;massless[n]=20.;continue
        i=int(h[2]);assert i==len(rows[n])+1
        values=list(map(float,next(lines).split()));assert len(values)==12
        cp,m0,m1,t0,hc,ta,t1,air,u0,u1,change,reported=values
        assert cp==2. and m0==m1==.5 and ta==20. and hc==1./n and t0==last[n]
        expected=(ex(cp)*ex(m0)*ex(t0)+ex(hc)*ex(ta))/(ex(cp)*ex(m1)+ex(hc));assert t1==float(expected)
        actual_air=ex(hc)*(ex(ta)-ex(t1));actual0=ex(cp)*ex(m0)*ex(t0);actual1=ex(cp)*ex(m1)*ex(t1)
        residual=actual_air-(actual1-actual0);assert residual.copy_abs()<=D('1e-9')
        for observed,actual in [(air,actual_air),(u0,actual0),(u1,actual1),(change,actual1-actual0),(reported,residual)]:assert (ex(observed)-actual).copy_abs()<=D('1e-9')
        net[n]+=actual_air;cumulative=actual1-D(10)-net[n];assert cumulative.copy_abs()<=D('1e-9')
        maximum=max(maximum,residual.copy_abs());max_prefix=max(max_prefix,cumulative.copy_abs());bound[n]+=ex(math.ulp(t1))/2
        rows[n].append(dict(step=i,temperature=t1,independent_residual_J_cm2=str(residual),independent_prefix_J_cm2=str(cumulative)));last[n]=t1
    assert all(len(rows[n])==n for n in rows) and set(massless)==set(rows)
    exact=D(20)-D(10)*(-D(1)).exp();endpoints={};previous_error=None
    for n in rows:
        discrete=D(20)-D(10)/(D(1)+D(1)/n)**n;roundoff=(ex(last[n])-discrete).copy_abs()
        assert roundoff<=bound[n] and D(10)<ex(last[n])<exact<D(20)
        error=exact-ex(last[n]);assert previous_error is None or error<previous_error;previous_error=error
        endpoints[str(n)]=dict(actual_temperature=last[n],exact_discrete_temperature=str(discrete),continuous_temperature=str(exact),continuous_error=str(error),actual_discrete_roundoff=str(roundoff),derived_accumulated_half_ulp_bound=str(bound[n]))
    return dict(status='INDEPENDENT_FINITE_TISSUE_RELAXATION_DISCRETE_ROOTS_ENERGY_PREFIXES_AND_REFINEMENT_PASS',
                endpoints=endpoints,thermal_prefixes=sum(map(len,rows.values())),prefixes={str(n):v for n,v in rows.items()},
                maximum_absolute_local_residual_J_cm2=str(maximum),maximum_absolute_prefix_residual_J_cm2=str(max_prefix),
                literal_massless_equilibrium_controls=massless,fixed_energy_gate_J_cm2='1e-9',
                whole_crop_or_frost_or_historical_equivalence_qualified=False,model_executions=0,compiler_executions=0)

def inspect(raw,output):
    assert not git('status','--porcelain');profiles={}
    for opt in ['O0','O2']:
        q=json.loads((raw/('RELAXATION_EXECUTION_'+opt+'117.json')).read_bytes());assert q['status']=='ACTUAL_REUSED117_COMPONENT_THERMAL_RELAXATION_CALLER_RETURNED'
        assert len(q['events'])==3 and all(e['returncode']==0 for e in q['events'])
        assert H(Path(q['events'][2]['argv'][0]).read_bytes())==q['actual_executable_sha256']
        assert not q['physical_component_recompiled'] and not q['legacy_physics_recompiled']
        profiles[opt]=read(raw,opt)
    q=dict(status='LOCAL_O0_O2_REUSED_COMPONENT_FINITE_TISSUE_TRANSIENT_RELAXATION_AND_REFINEMENT_PASS',
      actual_reader_source=git('rev-parse','HEAD').decode().strip(),profiles=profiles,
      thermal_prefixes=sum(x['thermal_prefixes'] for x in profiles.values()),compiler_executions=0,model_executions=0,
      whole_crop_or_frost_or_historical_equivalence_qualified=False,root_task_active=True)
    output.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items() if k!='profiles'}));return q

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path);p.add_argument('--raw',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2']);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.opt:run(a.work,a.raw,a.opt)
    else:inspect(a.raw,a.output)
