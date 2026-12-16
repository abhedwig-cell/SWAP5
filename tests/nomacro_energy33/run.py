"""Measured tiny real open-phase closure; independent raw readback and retries."""
import argparse,hashlib,json,math,os,pathlib,shutil,subprocess,time
from decimal import Decimal as D
from tests.nomacro_energy33.reference import Record,qualify
ROOT=pathlib.Path(__file__).resolve().parents[2]
BASE='19b950d208f674a85ae95ff00add3cda534591c9'
H=lambda b:hashlib.sha256(b).hexdigest()
SOURCES=['src/process/mod_phase_energy13.f90','src/process/mod_pure_water_phase31.f90','src/process/mod_open_water_phase33.f90','tests/nomacro_energy33/driver.f90']
ORDER=['cp','tmin','tmax','known','owner','liquid','ice','t','tk','snow','rain','snow_t','rain_t','heat','subl','retention','fk','fo','sk','rk']
def scenarios():
 out=[]
 def add(name,status=0,**kw):
  c=dict(cp=2100.,tmin=-50.,tmax=50.,known=1,owner=1,liquid=0.,ice=10.,t=-5.,tk=1,snow=0.,rain=0.,snow_t=0.,rain_t=0.,heat=0.,subl=0.,retention=.1,fk=1,fo=1,sk=1,rk=1);c.update(kw);out.append(dict(name=name,status=status,input=c))
 add('stationary-cold-ice');add('warm-cold-ice',heat=52500.)
 add('ice-to-zero',heat=105000.);add('partial-melt-retained',heat=105000.+166790.)
 add('partial-melt-drain',heat=105000.+1667900.)
 add('complete-melt',heat=105000.+3335800.)
 add('complete-melt-warm-export',heat=105000.+3753800.)
 add('liquid-drain',liquid=10.,ice=0.,t=10.)
 add('liquid-to-zero-drain',liquid=10.,ice=0.,t=10.,heat=-418000.)
 add('partial-freeze-retain',liquid=10.,ice=0.,t=0.,heat=-1667900.,retention=1.)
 add('freeze-and-cool',liquid=10.,ice=0.,t=10.,heat=-3967800.)
 add('snowfall-on-cold-ice',snow=2.,snow_t=-10.)
 add('rain-melts-cold-snow',rain=2.,rain_t=10.)
 add('snow-freezes-warm-rain',liquid=10.,ice=0.,t=5.,snow=2.,snow_t=-10.)
 add('opposing-incoming-phases',snow=2.,rain=2.,snow_t=-15.,rain_t=20.,heat=100000.)
 add('empty-refill-snow',ice=0.,t=0.,tk=0,snow=1.,snow_t=-10.)
 add('empty-refill-rain-warm-export',ice=0.,t=0.,tk=0,rain=1.,rain_t=10.)
 add('empty-stationary',ice=0.,t=0.,tk=0)
 add('isothermal-sublimation',ice=1.,subl=.25,heat=708996.25)
 add('complete-sublimation-empty',ice=1.,subl=1.,heat=2835985.)
 add('sublimation-then-warm-liquid-export',subl=.25,heat=4000000.)
 add('inactive-unknown-NaN-donors',snow_t='NaN',rain_t='NaN',sk=0,rk=0,heat=100000.)
 add('zero-retention',t=0.,heat=1667900.,retention=0.)
 add('unit-retention',t=0.,heat=1667900.,retention=1.)
 add('nonbinary-masses',ice=.07,liquid=.03,t=0.,snow=.02,rain=.01,snow_t=-3.,rain_t=4.,heat=1234.5)
 add('unknown-properties',3301,known=0);add('missing-property-owner',3301,owner=0)
 add('unknown-forcing',3301,fk=0);add('missing-forcing-owner',3301,fo=0)
 add('nonfinite-heat',3301,heat='NaN');add('negative-snow',3301,snow=-1.)
 add('negative-sublimation',3301,subl=-1.);add('negative-retention',3301,retention=-1.)
 add('excessive-retention',3301,retention=1.1)
 add('negative-prior',3302,liquid=-1.);add('unavailable-active-temperature',3302,tk=0)
 add('invalid-cold-liquid',3302,liquid=1.);add('invalid-empty-temperature',3302,ice=0.,tk=0)
 add('active-snow-donor-missing',3303,snow=1.,sk=0)
 add('active-rain-donor-missing',3303,rain=1.,rk=0)
 add('active-snow-donor-NaN',3303,snow=1.,snow_t='NaN')
 add('active-rain-donor-NaN',3303,rain=1.,rain_t='NaN')
 add('positive-ice-donor',3303,snow=1.,snow_t=1.)
 add('negative-liquid-donor',3303,rain=1.,rain_t=-1.)
 add('mix-caloric-unrepresentable',3304,ice=0.,liquid=1e12,t=1.,rain=.1,rain_t=2.)
 add('excess-sublimation',3305,subl=11.,heat=4e7)
 add('sublimation-heat-shortage',3305,subl=.25,heat=1.)
 add('empty-no-heat-receiver',3306,ice=0.,t=0.,tk=0,heat=1.)
 add('complete-sublimation-no-heat-receiver',3306,ice=1.,subl=1.,heat=2835986.)
 add('late-cold-range',3306,heat=-1e9)
 add('late-warm-range',3306,heat=1e9)
 return out
def request(cases):return str(len(cases))+'\n'+'\n'.join(' '.join(str(v['input'][k]) for k in ORDER) for v in cases)+'\n'
def read_output(folder):
 cases=scenarios();assert json.loads((folder/'SCENARIOS.json').read_bytes())==cases
 assert (folder/'REQUEST.txt').read_text()==request(cases)
 assert (folder/'STDERR.txt').read_bytes()==b''
 lines=(folder/'STDOUT.txt').read_text().splitlines();assert len(lines)==len(cases)*9
 reports=[]
 for i,case in enumerate(cases,1):
  before=(folder/f'input-before-{i}.bin').read_bytes()
  assert before==(folder/f'input-after-{i}.bin').read_bytes()==(folder/f'input-retry-{i}.bin').read_bytes()
  body=(folder/f'result-{i}.bin').read_bytes();assert body==(folder/f'retry-{i}.bin').read_bytes()
  assert (folder/'baseline.bin').read_bytes()==(folder/f'baseline-retry-{i}.bin').read_bytes()
  r=Record(body).result();v=lines[(i-1)*9].split();assert v[:2]==['CASE',str(i)] and int(v[2])==r['status']
  q=qualify(case,r);q.update(input_bytes_exact=True,complete_result_retry_bytes_exact=True,post_case_fixed_baseline_bytes_exact=True,actual_result_bytes_sha256=H(body));reports.append(q)
 result=dict(status='OPEN_PHASE_ACTUAL_SOURCE_LOCAL_FIXED_MASS_ENERGY_ALL_STAGES_AND_COMPLETE_RETRY_PASS',positive_cases=sum(x['status']==0 for x in reports),negative_cases=sum(x['status']!=0 for x in reports),maximum_full_energy_J_m2=str(max(abs(D(x.get('independent_full_energy_residual_J_m2','0'))) for x in reports)),fixed_energy_gate_J_m2='1e-5',fixed_mass_gate_kg_m2='1e-12',reports=reports,application_native_qualified=False,whole_original_snow_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',old_model_periods_repeated=0,excluded_pair_actual_selections=0)
 return result
def run(output,opt):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 assert not subprocess.check_output(['git','diff',BASE,'HEAD','--',*SOURCES[:2]],cwd=ROOT)
 output.mkdir(exist_ok=False,parents=True);compiler=pathlib.Path(shutil.which('gfortran'));flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-fcheck=all','-fno-fast-math','-ffpe-trap=zero,overflow']
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip();calls=[];objects=[]
 meta=dict(actual_source=head,compiler_sha256=H(compiler.read_bytes()),compiler_version=subprocess.check_output([str(compiler),'--version']).decode().splitlines()[0],optimization=opt,flags=flags,sources={path:H((ROOT/path).read_bytes()) for path in SOURCES},methods={path:H((ROOT/path).read_bytes()) for path in ['tests/nomacro_energy33/run.py','tests/nomacro_energy33/reference.py']},original_B1_units_compiled=0,original_legacy_Snow_compiled=0,old_model_periods_repeated=0)
 (output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2)+'\n');start=time.perf_counter()
 def command(cmd,label):
  p=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60);(output/(label+'.stdout')).write_bytes(p.stdout);(output/(label+'.stderr')).write_bytes(p.stderr);calls.append(dict(argv=list(map(str,cmd)),returncode=p.returncode));(output/'INVOCATIONS.json').write_text(json.dumps(calls,indent=2));assert p.returncode==0,(label,p.stderr.decode(errors='replace'))
 for index,path in enumerate(SOURCES):
  target=output/(str(index)+'.o');command([str(compiler),*flags,'-J'+str(output),'-I'+str(output),'-c',str(ROOT/path),'-o',str(target)],str(index));objects.append(target)
 exe=output/('phase33.exe' if os.name=='nt' else 'phase33');command([str(compiler),*flags,*map(str,objects),'-o',str(exe)],'link')
 meta.update(objects={p.name:H(p.read_bytes()) for p in objects},executable_sha256=H(exe.read_bytes()),invocations=calls,compile_link_seconds=time.perf_counter()-start)
 (output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n');cases=scenarios();body=request(cases);(output/'SCENARIOS.json').write_text(json.dumps(cases,indent=2));(output/'REQUEST.txt').write_text(body)
 start=time.perf_counter();p=subprocess.run([str(exe)],input=body.encode(),cwd=output,capture_output=True,timeout=20);(output/'STDOUT.txt').write_bytes(p.stdout);(output/'STDERR.txt').write_bytes(p.stderr);(output/'EXECUTION.json').write_text(json.dumps(dict(returncode=p.returncode,seconds=time.perf_counter()-start),indent=2));assert p.returncode==0,p.stderr.decode(errors='replace')
 r=read_output(output);r.update(actual_source=head,compiler_sha256=meta['compiler_sha256'],optimization=opt)
 (output/'RESULT.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='reports'}));return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
