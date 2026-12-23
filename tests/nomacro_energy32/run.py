"""Measured eight-unit real joint trial; no original B1 or old model periods."""
import argparse,hashlib,json,os,pathlib,shutil,subprocess,sys,time
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy32.reference import observe
from tests.nomacro_energy32.source import check
H=lambda b:hashlib.sha256(b).hexdigest()
SOURCES=['src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90',
 'src/process/mod_soil_energy08.f90','app/soil_energy08/packet.f90','src/process/mod_phase_energy13.f90',
 'src/process/mod_pure_water_phase31.f90','src/process/mod_phase_soil_contact32.f90','tests/nomacro_energy32/driver.f90']
def scenarios():
 cases=[]
 def add(name,l,i,t,q,k=.2,mode=0,status=0,late=False,**changes):
  data=dict(mode=mode,cp=2100.,tmin=-50.,tmax=50.,known=1,owner=1,liquid=l,ice=i,t=t,q=q,hknown=1,k=k);data.update(changes)
  cases.append(dict(name=name,input=data,expected_status=status,requires_actual_produced_soil_before_refusal=late))
 add('cold-content-contact',0,10,-5,0)
 add('coexist-contact-melt',3,7,0,0)
 add('complete-melt-and-warm',0,10,0,3753800)
 add('full-melt-crossing',0,10,0,3335800)
 add('partial-refreeze',10,0,0,-1667900)
 add('complete-freeze-and-cool',10,0,0,-3545800)
 add('warm-phase-heats-soil',10,0,30,0)
 add('zero-contact-cold-content',0,10,-5,105000,k=0)
 add('zero-contact-liquid-warm',10,0,0,418000,k=0)
 add('active-water-gas-cold-contact',0,10,-5,0,mode=1)
 add('active-water-gas-coexist-contact',3,7,0,0,mode=1)
 add('active-water-gas-complete-melt',0,10,0,3753800,mode=1)
 add('external-bottom-heat-cold-contact',0,10,-5,0,mode=2)
 add('external-bottom-heat-reverse-contact',10,0,30,0,mode=2)
 add('unavailable-inactive-bottom-donor',0,10,-5,0,mode=3)
 add('small-nonbinary-phase-mass',.03,.07,0,100,k=.01)
 add('coexist-contact-refreeze',3,7,0,-333580)
 add('weak-finite-contact',0,10,-5,0,k=1e-10)
 add('stronger-coexist-contact',0,10,0,0,k=.8)
 add('active-water-gas-reverse-contact',10,0,30,-10000,mode=1)
 add('unknown-phase-heat',0,10,0,0,status=3201,hknown=0)
 add('nonfinite-phase-heat',0,10,0,'NaN',status=3201)
 add('negative-contact',0,10,0,0,k=-.1,status=3201)
 add('nonfinite-contact',0,10,0,0,k='NaN',status=3201)
 add('unknown-properties',0,10,0,0,status=3203,known=0)
 add('unknown-properties-owner',0,10,0,0,status=3203,owner=0)
 add('invalid-ice-capacity',0,10,0,0,status=3203,cp=0)
 add('nonfinite-ice-capacity',0,10,0,0,status=3203,cp='NaN')
 add('inconsistent-cold-liquid',1,9,-1,0,status=3203)
 add('empty-phase-volume',0,0,0,0,status=3203)
 add('late-cold-range',0,10,-40,-1e6,status=3204,late=True)
 add('late-warm-range',0,10,0,1e10,status=3204,late=True)
 add('late-caloric-unrepresentable',1e12,0,1,1,k=0,status=3203,late=True)
 add('unsupported-soil-phase',0,10,-5,0,mode=4,status=3202)
 add('conflicting-owned-top-contact',0,10,-5,0,mode=5,status=3201)
 add('missing-active-water-donor',0,10,-5,0,mode=6,status=3202)
 add('soil-freezing-outside-domain',0,10,-40,0,k=1000,status=3202,late=True)
 return cases

def run(output,opt):
 scope=check();output.mkdir(exist_ok=False,parents=True);compiler=pathlib.Path(shutil.which('gfortran'))
 flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-fcheck=all','-fno-fast-math','-ffpe-trap=zero,overflow']
 methods=['tests/nomacro_energy32/run.py','tests/nomacro_energy32/reference.py','reference/soil-energy08/oracle.py']
 build=dict(actual_source=scope['actual_head'],scope=scope,compiler_sha256=H(compiler.read_bytes()),compiler_version=subprocess.check_output([str(compiler),'--version']).decode().splitlines()[0],optimization=opt,flags=flags,sources={n:H((ROOT/n).read_bytes()) for n in SOURCES},methods={n:H((ROOT/n).read_bytes()) for n in methods},invocations=[],original_B1_units_compiled=0,old_model_periods_repeated=0)
 started=time.perf_counter();objects=[]
 def save(): (output/'BUILD_ATTEMPT.json').write_text(json.dumps(build,indent=2)+'\n')
 def invoke(args,label):
  p=subprocess.run(args,cwd=output,capture_output=True);(output/(label+'.stdout')).write_bytes(p.stdout);(output/(label+'.stderr')).write_bytes(p.stderr)
  build['invocations'].append(dict(argv=args,returncode=p.returncode,stdout_sha256=H(p.stdout),stderr_sha256=H(p.stderr)));save();assert p.returncode==0,p.stderr.decode(errors='replace')
 save()
 for i,name in enumerate(SOURCES):
  target=output/(str(i)+'.o');invoke([str(compiler),*flags,'-J'+str(output),'-I'+str(output),'-c',str(ROOT/name),'-o',str(target)],str(i));objects.append(target)
 exe=output/('contact32.exe' if os.name=='nt' else 'contact32');invoke([str(compiler),*flags,*map(str,objects),'-o',str(exe)],'link')
 build.update(objects={p.name:H(p.read_bytes()) for p in objects},executable_sha256=H(exe.read_bytes()),compile_link_seconds=time.perf_counter()-started)
 (output/'BUILD.json').write_text(json.dumps(build,indent=2)+'\n');cases=scenarios();order=['mode','cp','tmin','tmax','known','owner','liquid','ice','t','q','hknown','k']
 body=str(len(cases))+'\n'+'\n'.join(' '.join(str(c['input'][k]) for k in order) for c in cases)+'\n';(output/'REQUEST.txt').write_text(body);(output/'SCENARIOS.json').write_text(json.dumps(cases,indent=2)+'\n')
 started=time.perf_counter();p=subprocess.run([str(exe)],cwd=output,input=body.encode(),capture_output=True);(output/'STDOUT.txt').write_bytes(p.stdout);(output/'STDERR.txt').write_bytes(p.stderr)
 (output/'EXECUTION.json').write_text(json.dumps(dict(returncode=p.returncode,seconds=time.perf_counter()-started,actual_source=build['actual_source'],executable_sha256=build['executable_sha256'],status='EXECUTED_INDEPENDENT_QUALIFICATION_PENDING',scalar_probe_ordinals_are_not_model_days=True),indent=2)+'\n');assert p.returncode==0,p.stderr.decode(errors='replace')
 result=observe(output,cases);result.update(actual_source=build['actual_source'],compiler_sha256=build['compiler_sha256'],optimization=opt,actual_objects=8,actual_compile_link_invocations=len(build['invocations']),original_B1_units_compiled=0,old_model_periods_repeated=0,actual_input_preservation_observer_neutrality_and_complete_retry_exact=True)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='reports'}));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
