"""Small actual two-module phase inverse, independent monotone-graph oracle."""
import argparse,hashlib,json,math,os,pathlib,shutil,subprocess,time
from decimal import Decimal as D,localcontext
ROOT=pathlib.Path(__file__).resolve().parents[2]
BASE='50be7e0580a5d6d1f8282044a597d04f1a9a0da4'
H=lambda b:hashlib.sha256(b).hexdigest()
SOURCES=['src/process/mod_phase_energy13.f90','src/process/mod_pure_water_phase31.f90','tests/nomacro_energy31/driver.f90']

def scenarios():
 cases=[]
 def add(name,liquid,ice,t,q,status=0,**changes):
  v=dict(cp=2100.,tmin=-50.,tmax=50.,known=1,owner=1,liquid=liquid,ice=ice,t=t,q=q,hknown=1);v.update(changes);cases.append(dict(name=name,input=v,expected_status=status))
 for name,l,i,t,q in [
  ('cold-ice-warming',0,10,-10,105000),('ice-to-zero',0,10,-10,210000),
  ('half-melt',0,10,0,1667900),('complete-melt',0,10,0,3335800),
  ('melt-and-warm',0,10,0,3753800),('warm-liquid-cooling',10,0,10,-209000),
  ('liquid-to-zero',10,0,10,-418000),('half-freeze',10,0,0,-1667900),
  ('complete-freeze',10,0,0,-3335800),('freeze-and-cool',10,0,0,-3545800),
  ('coexist-melt',3,7,0,333580),('coexist-freeze',3,7,0,-333580),
  ('stationary-ice',0,10,-10,0),('stationary-liquid',10,0,10,0),
  ('stationary-coexist',3,7,0,0),('small-nonbinary-mass',.03,.07,0,1234.5),
  ('exact-cold-limit',0,10,-40,-210000),('exact-warm-limit',10,0,40,418000)]:add(name,l,i,t,q)
 add('unknown-properties',0,10,0,1,3101,known=0)
 add('unknown-property-owner',0,10,0,1,3101,owner=0)
 add('zero-ice-capacity',0,10,0,1,3101,cp=0)
 add('nonfinite-capacity',0,10,0,1,3101,cp='NaN')
 add('bad-range',0,10,0,1,3101,tmin=0)
 add('phase-contrast-crossing',0,10,0,1,3101,tmin=-1000)
 add('negative-liquid',-1,10,0,1,3102)
 add('empty',0,0,0,1,3102)
 add('cold-liquid',1,9,-1,1,3102)
 add('warm-ice',1,9,1,1,3102)
 add('nonfinite-prior',0,10,'NaN',1,3102)
 add('prior-out-of-range',0,10,-60,1,3102)
 add('unknown-heat',0,10,0,1,3103,hknown=0)
 add('unknown-zero-heat',0,10,0,0,3103,hknown=0)
 add('nonfinite-heat',0,10,0,'NaN',3103)
 add('late-cold-range',0,10,-40,-420000,3105)
 add('late-warm-range',10,0,40,836000,3105)
 add('late-caloric-unrepresentable',1e12,0,1,1,3106)
 return cases

def oracle(c):
 # One continuous monotone equilibrium graph; no production piecewise inverse.
 with localcontext() as ctx:
  ctx.prec=100;ex=lambda k:D.from_float(float(c[k]));mass=ex('liquid')+ex('ice')
  target=ex('liquid')*D(4180)*ex('t')+ex('ice')*(-D(333580)+ex('cp')*ex('t'))+ex('q')
  def graph(x):
   if x<0:liquid=D(0);ice=mass;t=-x*ex('tmin')
   elif x<=1:liquid=mass*x;ice=mass-liquid;t=D(0)
   else:liquid=mass;ice=D(0);t=(x-1)*ex('tmax')
   return liquid,ice,t,liquid*D(4180)*t+ice*(-D(333580)+ex('cp')*t)
  lo,hi=D(-1),D(2)
  assert graph(lo)[3]<=target<=graph(hi)[3]
  for _ in range(384):
   mid=(lo+hi)/2
   if graph(mid)[3]<target:lo=mid
   else:hi=mid
  l,i,t,u=graph((lo+hi)/2);return dict(liquid=str(l),ice=str(i),temperature=str(t),target=str(target),mass=str(mass))

def run(output,opt):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 assert not subprocess.check_output(['git','diff',BASE,'HEAD','--','src/process/mod_phase_energy13.f90'],cwd=ROOT)
 output.mkdir(exist_ok=False,parents=True);compiler=pathlib.Path(shutil.which('gfortran'));flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-fcheck=all','-fno-fast-math','-ffpe-trap=zero,overflow']
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip();calls=[];started=time.perf_counter();objects=[]
 for index,path in enumerate(SOURCES):
  target=output/(str(index)+'.o');args=[str(compiler),*flags,'-J'+str(output),'-I'+str(output),'-c',str(ROOT/path),'-o',str(target)]
  p=subprocess.run(args,cwd=output,capture_output=True);(output/(str(index)+'.stdout')).write_bytes(p.stdout);(output/(str(index)+'.stderr')).write_bytes(p.stderr);calls.append(dict(argv=args,returncode=p.returncode));assert p.returncode==0,p.stderr.decode(errors='replace');objects.append(target)
 exe=output/('phase31.exe' if os.name=='nt' else 'phase31');args=[str(compiler),*flags,*map(str,objects),'-o',str(exe)];p=subprocess.run(args,cwd=output,capture_output=True);(output/'link.stderr').write_bytes(p.stderr);calls.append(dict(argv=args,returncode=p.returncode));assert p.returncode==0
 build=dict(actual_source=head,compiler_sha256=H(compiler.read_bytes()),compiler_version=subprocess.check_output([str(compiler),'--version']).decode().splitlines()[0],optimization=opt,flags=flags,sources={path:H((ROOT/path).read_bytes()) for path in SOURCES},objects={p.name:H(p.read_bytes()) for p in objects},executable_sha256=H(exe.read_bytes()),invocations=calls,compile_link_seconds=time.perf_counter()-started,original_B1_units_compiled=0,old_model_periods_repeated=0)
 (output/'BUILD.json').write_text(json.dumps(build,indent=2)+'\n')
 cases=scenarios();order=['cp','tmin','tmax','known','owner','liquid','ice','t','q','hknown'];body=str(len(cases))+'\n'+'\n'.join(' '.join(str(v['input'][k]) for k in order) for v in cases)+'\n';(output/'REQUEST.txt').write_text(body)
 (output/'SCENARIOS.json').write_text(json.dumps(cases,indent=2)+'\n')
 p=subprocess.run([str(exe)],input=body.encode(),cwd=output,capture_output=True);(output/'STDOUT.txt').write_bytes(p.stdout);(output/'STDERR.txt').write_bytes(p.stderr);assert p.returncode==0,p.stderr.decode(errors='replace')
 lines=p.stdout.decode().splitlines();assert len(lines)==len(cases);reports=[];maximum=D(0)
 with localcontext() as ctx:
  ctx.prec=100
  for index,(case,line) in enumerate(zip(cases,lines),1):
   v=line.split();assert v[:2]==['RESULT',str(index)];status=int(v[2]);assert status==case['expected_status'],(case['name'],status)
   assert v[5:7]==['F','F'] and v[13:15]==['F','F']
   record=dict(name=case['name'],status=status,actual_input_preservation_and_complete_exact_retry=True,candidate_available=v[4]=='T')
   if status:
    assert v[4]=='F' and list(map(float,v[7:10]))==[0.,0.,0.]
    if status==3106:assert v[3]=='T' # Actual post-inversion E13 refusal.
   else:
    assert v[3:5]==['T','T'] and v[11:13]==['T','T']
    actual=list(map(float,v[7:10]));expected=oracle(case['input']);c=case['input'];ex=lambda k:D.from_float(float(c[k]));l,i,t=map(D.from_float,actual)
    for value,key in zip(actual,['liquid','ice','temperature']):
     wanted=D(expected[key]);wanted=D(0) if abs(wanted)<D('1e-85') else wanted
     assert abs(D.from_float(value)-wanted)<=D.from_float(4*math.ulp(float(wanted)))+D('1e-85'),(case['name'],key,value,wanted)
    assert (t>=0 or l==0) and (t<=0 or i==0)
    mass=l+i-D(expected['mass']);energy=l*D(4180)*t+i*(-D(333580)+ex('cp')*t)-D(expected['target'])
    assert abs(mass)<=D('1e-12') and abs(energy)<=D('1e-5');assert abs(energy-D.from_float(float(v[17])))<D('1e-20')
    maximum=max(maximum,abs(energy));record.update(independent=expected,actual_liquid_ice_temperature=actual,independent_mass_residual_kg_m2=str(mass),independent_energy_residual_J_m2=str(energy),independent_bisection_iterations=384)
   reports.append(record)
 result=dict(status='ACTUAL_PURE_WATER_PHASE_INVERSE_FIXED_MASS_ENERGY_AND_EXACT_RETRY_LOCAL_PASS',actual_source=head,compiler_sha256=build['compiler_sha256'],optimization=opt,positive_cases=sum(q['status']==0 for q in reports),negative_cases=sum(q['status']!=0 for q in reports),maximum_independent_energy_residual_J_m2=str(maximum),fixed_energy_gate_J_m2='1e-5',fixed_mass_gate_kg_m2='1e-12',reports=reports,original_B1_units_compiled=0,old_model_periods_repeated=0,soil_freezing_curve_qualified=False,whole_original_snow_application_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',excluded_pair_actual_selections=0)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='reports'}));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
