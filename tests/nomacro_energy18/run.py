"""Bounded real production feedback; original/baseline ABI gate remains separate."""
import argparse,hashlib,json,shutil,subprocess,time
from decimal import Decimal as D,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
SOURCES=['src/process/mod_snow_process.f90','src/process/mod_phase_energy13.f90','src/process/mod_snow_phase_energy18.f90']
def observe(stdout):
    rows=iter(stdout.decode().splitlines());reports=[]
    with localcontext() as ctx:
        ctx.prec=100;ex=D.from_float
        for i in range(1,19):
            h=next(rows).split();assert h[:2]==['OBS',str(i)]
            evaluated=h[3]=='T';admissible=h[4]=='T';available=h[7]=='T'
            values=list(map(float,next(rows).split()));inputs=list(map(float,next(rows).split()))
            I0,I1,L0,L1,phi,drain,export,sub,snow,rain,temperature=values
            report=dict(case=i,status=int(h[2]),evaluated=evaluated,admissible=admissible,phase_status=int(h[6]),phase_available=available)
            if evaluated:
                actual=list(map(D,next(rows).split()));scale,ti,tr,heat,top,bottom,cpice=inputs
                # The public SI binding explicitly rounds each transported
                # amount to binary64; recompute inventories in100-digit D.
                mass=lambda v:ex(scale*v)
                mi=mass(I1)-mass(I0)-mass(snow)+mass(phi)+mass(sub)
                ml=mass(L1)-mass(L0)-mass(rain)-mass(phi)+mass(export)
                u0=-D(333580)*mass(I0);u1=-D(333580)*mass(I1)
                net=ex(heat)+ex(top)-ex(bottom)+mass(snow)*(-D(333580)+ex(cpice)*ex(ti))+mass(rain)*D(4180)*ex(tr)-mass(sub)*D(2501000)
                residual=u1-u0-net
                for a,b in zip(actual[:4],[u0,u1,net,residual]):assert abs(a-b)<D('1e-6'),(i,a,b)
                assert len(actual)==8
                for a,b in zip(actual[4:],[mi+ml,ml,D(0),mi]):assert abs(a-b)<D('1e-25'),(i,a,b)
                assert max(abs(mi),abs(ml))<=D('1e-12')
                assert admissible==(abs(residual)<=D('1e-5'))
                assert abs(ex(export)-ex(phi+drain))<D('1e-15')
                report.update(independent_mass_ice_kg_m2=str(mi),independent_mass_liquid_kg_m2=str(ml),independent_energy_J_m2=str(residual))
            assert admissible==(i in (1,6,7,8,9,10,11));reports.append(report)
        assert next(rows).strip()=='CURRENT_SNOW_QUERY_CALORIC_INPUT_INVARIANCE_AND_RETRY_PASS' and next(rows,None) is None
    return reports

def run(output,opt):
    output.mkdir(exist_ok=False);start=time.monotonic();compiler=Path(shutil.which('gfortran'));flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]
    assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
    source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip()
    for path in [*[ROOT/p for p in SOURCES],ROOT/'tests/nomacro_energy18/driver.f90']:
        options=flags if path.suffix=='.f90' and path.name!='driver.f90' else ['-O0',*flags[1:]]
        cmd=[str(compiler),*options,'-I',str(output),'-J',str(output),'-c',str(path)];commands.append(cmd)
        q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=40);(output/(path.stem+'.compile.stdout')).write_bytes(q.stdout);(output/(path.stem+'.compile.stderr')).write_bytes(q.stderr);assert q.returncode==0,(path,q.stderr)
    binary=output/'driver.exe';cmd=[str(compiler),*flags,*map(str,sorted(output.glob('*.o'))),'-o',str(binary)];commands.append(cmd)
    q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=30);(output/'link.stderr').write_bytes(q.stderr);assert q.returncode==0,q.stderr
    q=subprocess.run([str(binary)],cwd=output,capture_output=True,timeout=20);(output/'run.stdout').write_bytes(q.stdout);(output/'run.stderr').write_bytes(q.stderr);assert q.returncode==0,(q.stdout,q.stderr)
    reports=observe(q.stdout)
    result=dict(status='CURRENT_SNOW_PHASE_CALORIC_LOCAL_FEEDBACK_PASS_ORIGINAL_ABI_PORTABLE_ADMISSION_PENDING',actual_source=source,optimization=opt,compiler_sha256=H(compiler.read_bytes()),compiler_version=subprocess.check_output([str(compiler),'--version']).decode().splitlines()[0],sources={p:H((ROOT/p).read_bytes()) for p in SOURCES},commands=commands,compiled_production_units=3,original_legacy_compiles=0,positive_controls=7,refusal_or_unbalanced_controls=11,complete_input_invariance_and_same_process_retries=18,observations=reports,original_and_baseline_binary_ABI_qualified=False,whole_snow_application_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,old_model_periods_repeated=0,excluded_pair_actual_selections=0,wall_seconds=time.monotonic()-start)
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k not in ('observations','commands','sources')}));return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
