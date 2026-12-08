"""Small actual coupled-interface probes; never replay an old primary period."""
import argparse,hashlib,json,pathlib,shutil,subprocess,time
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2]
BASE='377eee4e0d5f20a520f8775046a74d58aa164b5a'
H=lambda b:hashlib.sha256(b).hexdigest()
OLD=['src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90',
 'src/process/mod_soil_energy08.f90','src/process/mod_snow_process.f90',
 'src/process/mod_phase_energy13.f90','src/process/mod_snow_phase_energy18.f90']
NEW=['src/process/mod_soil_snow_energy27.f90','tests/nomacro_energy27/driver.f90']

def git(*a):return subprocess.check_output(['git',*a],cwd=ROOT)

def read(body):
    rows=iter(body.decode().splitlines());reports=[]
    with localcontext() as ctx:
        ctx.prec=100;ex=D.from_float
        for case in range(1,31):
            head=next(rows).split();assert head[:2]==['CASE',str(case)]
            good=head[3]=='T';assert good==(case in (1,30));status=int(head[2])
            result=dict(case=case,status=status,candidate_available=good)
            if good:
                # The reader uses only source inputs and actual candidate temperatures,
                # not the production component or its published residual as an oracle.
                energy=list(map(float,next(rows).split()[1:]));snow=list(map(float,next(rows).split()[1:]));nodes=[]
                while True:
                    line=next(rows).split()
                    if line==['ENDCASE']:break
                    assert line[0]=='SOIL';nodes.append(list(map(float,line[2:])))
                assert len(nodes)==(1 if case==1 else 2)
                soil0=soil1=external=D(0)
                for dz,por,solid,cw,cg,w0,w1,t0,t1,gas_out,top,bottom in nodes:
                    assert cw==4.18 and cg==.001212
                    soil0+=ex(dz)*(ex(solid)+ex(cw)*ex(w0)+ex(cg)*(ex(por)-ex(w0)))*ex(t0)
                    soil1+=ex(dz)*(ex(solid)+ex(cw)*ex(w1)+ex(cg)*(ex(por)-ex(w1)))*ex(t1)
                    external-=ex(cg)*ex(gas_out)*ex(t1)
                    assert abs(ex(dz)*(ex(w1)-ex(w0))-ex(top)+ex(bottom))<=D('1e-12')
                    assert abs(ex(t1)-1)<=D('1e-10')
                s0,l0,s1,l1,melt,export,heat,g=snow
                assert s0==1 and l0==l1==0 and heat==0
                assert melt==export==(.0625 if case==1 else 0)
                assert s1==s0-melt
                snow0=-D(333580)*ex(10*(s0-l0))/10000
                snow1=-D(333580)*ex(10*(s1-l1))/10000
                snow_external=ex(heat)/10000
                residual=(soil1-soil0)+(snow1-snow0)-external-snow_external
                contact=-ex(g)*ex(nodes[0][8])
                snow_residual=(snow1-snow0)+contact-snow_external
                soil_residual=soil1-soil0-contact-external
                assert max(abs(residual),abs(snow_residual),abs(soil_residual))<=D('1e-9')
                assert abs(ex(energy[7])-contact)<=D('1e-12')
                for published,actual in zip(energy[:7],[soil0,soil1,snow0,snow1,external,snow_external,residual]):
                    assert abs(ex(published)-actual)<=D('1e-12'),(case,published,str(actual))
                result.update(independent_soil_residual_J_cm2=str(soil_residual),
                    independent_snow_residual_J_cm2=str(snow_residual),
                    independent_whole_residual_J_cm2=str(residual),
                    actual_nonzero_internal_contact=case==1,
                    analytic_temperature_max_error=max(abs(q[8]-1) for q in nodes))
            reports.append(result)
        assert next(rows).strip()=='SOIL_SNOW27_INPUT_INVARIANCE_AND_REAL_PRODUCTION_RETRY_PASS'
        assert next(rows,None) is None
    assert reports[1]['status']==2704 # actual independent heat mismatch, not input refusal
    assert reports[9]['status']==reports[10]['status']==2703 # actual water/gas ledger refusals
    return reports

def run(output,opt):
    assert not git('status','--porcelain=v1','--untracked-files=all')
    source=git('rev-parse','HEAD').decode().strip()
    changes=git('diff','--name-only',BASE,source).decode().splitlines()
    assert all(p.startswith(('integration/nomacro-energy27/','tests/nomacro_energy27/')) or p==NEW[0] for p in changes)
    for path in OLD:assert (ROOT/path).read_bytes().replace(b'\r\n',b'\n')==git('cat-file','blob',BASE+':'+path)
    old=(ROOT/'tests/nomacro_energy18/driver.f90').read_text();helpers=old[old.index(' function capture_snow('):old.rindex('end program')]
    helpers=helpers.replace(' function capture_result(r)result(bytes)',' function snow_capture_result(r)result(bytes)')
    assert (ROOT/NEW[1]).read_text().endswith(helpers+'end program\n')
    output.mkdir(exist_ok=False);compiler=pathlib.Path(shutil.which('gfortran'));flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[];start=time.monotonic()
    pins={p:H((ROOT/p).read_bytes()) for p in OLD+NEW}
    (output/'BEFORE_COMPILE.json').write_text(json.dumps(dict(actual_source=source,sources=pins,compiler_sha256=H(compiler.read_bytes())),indent=2)+'\n')
    for path in OLD+NEW:
        command=[str(compiler),*flags,'-J',str(output),'-I',str(output),'-c',str(ROOT/path)];commands.append(command)
        q=subprocess.run(command,cwd=output,capture_output=True,timeout=45)
        (output/(pathlib.Path(path).stem+'.compile.stdout')).write_bytes(q.stdout)
        (output/(pathlib.Path(path).stem+'.compile.stderr')).write_bytes(q.stderr)
        assert q.returncode==0,(path,q.stderr.decode(errors='replace'))
    binary=output/('driver.exe' if __import__('os').name=='nt' else 'driver')
    command=[str(compiler),*flags,*map(str,sorted(output.glob('*.o'))),'-o',str(binary)];commands.append(command)
    q=subprocess.run(command,cwd=output,capture_output=True,timeout=30);(output/'link.stderr').write_bytes(q.stderr);assert q.returncode==0,q.stderr
    q=subprocess.run([str(binary)],cwd=output,capture_output=True,timeout=30)
    (output/'run.stdout').write_bytes(q.stdout);(output/'run.stderr').write_bytes(q.stderr)
    assert q.returncode==0,(q.stdout.decode(errors='replace'),q.stderr.decode(errors='replace'))
    reports=read(q.stdout)
    result=dict(status='LOCAL_COUPLED_INTERFACE_FULL_INVENTORY_AND_RETRY_PASS',actual_source=source,optimization=opt,
        compiler_sha256=H(compiler.read_bytes()),compiler_version=subprocess.check_output([str(compiler),'--version']).decode().splitlines()[0],
        sources=pins,commands=commands,objects={p.name:H(p.read_bytes()) for p in output.glob('*.o')},
        binary_sha256=H(binary.read_bytes()),observations=reports,positive_component_cases=2,
        refusal_cases=28,full_input_semantic_byte_and_shape_checks=30,exact_same_process_valid_retries=30,
        whole_snow_application_qualified=False,whole_SWAP_energy_qualified=False,canonical_admitted=False,
        historical_scientific_equivalence='NOT_QUALIFIED',old_model_periods_repeated=0,excluded_pair_actual_selections=0,
        wall_seconds=time.monotonic()-start)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('sources','commands','objects','observations')}))
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True)
    a=p.parse_args();run(a.output.resolve(),a.opt)
