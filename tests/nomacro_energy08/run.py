"""Compile the actual E08 interface; compare physical cell laws to E08-REF."""
from pathlib import Path
import argparse,copy,hashlib,importlib.util,json,math,os,shutil,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('energy08_oracle',ROOT/'reference/soil-energy08/oracle.py');oracle=importlib.util.module_from_spec(spec);spec.loader.exec_module(oracle)
H=lambda b:hashlib.sha256(b).hexdigest()
SOURCES=['src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90','tests/nomacro_energy08/driver.f90']

def case(n=3):
 c=dict(reference=0.,water_cp=4.18,gas_cp=.001212,dz=[1.+i%3 for i in range(n)],porosity=[.45]*n,solid=[1.2+.02*(i%3) for i in range(n)],water0=[.2+.01*(i%3) for i in range(n)],temperature0=[10.+i%4 for i in range(n)],conductance=[.2+.1*(i%3) for i in range(n-1)],water_face=[0.]*(n+1),gas_face=[0.]*(n+1),water_in=[0.]*n,water_out=[0.]*n,gas_in=[0.]*n,gas_out=[0.]*n,water_source_t=[15.]*n,gas_source_t=[8.]*n,water_source_available=[True]*n,gas_source_available=[True]*n,water_boundary_t=[20.,25.],gas_boundary_t=[7.,9.],water_boundary_available=[True]*2,gas_boundary_available=[True]*2,heat_into=[0.,0.],contact=[0.,0.],contact_t=[20.,8.],heat_available=[True]*2,contact_available=[True]*2)
 c['water1']=c['water0'].copy();return c

def close_phases(c):
 n=len(c['dz']);c['water1']=[c['water0'][i]+(c['water_face'][i]-c['water_face'][i+1]+c['water_in'][i]-c['water_out'][i])/c['dz'][i] for i in range(n)]
 # Explicit modelled local-displacement-reservoir, not a measured legacy gas flow.
 change=[-c['dz'][i]*(c['water1'][i]-c['water0'][i])-(c['gas_face'][i]-c['gas_face'][i+1]) for i in range(n)]
 c['gas_in']=[max(v,0.) for v in change];c['gas_out']=[max(-v,0.) for v in change]
 return c

def scenarios():
 values={}
 c=case();c['temperature0']=[5.,10.,20.];values['conduction']=c
 c=case();c['temperature0']=[10.]*3;c['water_face']=[.01,.008,.006,.004];c['water_in']=[0.,.003,0.];c['water_out']=[.001,.002,.001];c['water_source_t']=[10.]*3;c['gas_source_t']=[10.]*3;c['water_boundary_t']=[10.]*2;c['gas_boundary_t']=[10.]*2;values['isothermal_displacement']=close_phases(c)
 c=copy.deepcopy(values['isothermal_displacement']);c['water_boundary_t']=[25.,30.];c['water_source_t']=[12.,15.,18.];c['gas_source_t']=[6.,7.,8.];values['rain_irrigation_root_drain']=c
 c=copy.deepcopy(c);c['water_face']=[-v for v in c['water_face']];values['reverse_groundwater']=close_phases(c)
 c=copy.deepcopy(values['rain_irrigation_root_drain']);c['gas_face']=[-v for v in c['water_face']];values['explicit_gas_counterflow']=close_phases(c)
 c=copy.deepcopy(values['rain_irrigation_root_drain']);c['contact']=[.5,.4];c['heat_into']=[.03,-.01];values['thermal_contacts']=c
 c=case();c['water_in'][1]=c['water_out'][1]=.02;c['water_source_t'][1]=40.;values['gross_opposing_liquid']=close_phases(c)
 c=case();c['gas_in'][1]=c['gas_out'][1]=.01;c['gas_source_t'][1]=50.;values['gross_opposing_gas']=c
 c=case(1);c['contact']=[.4,.1];values['one_cell_contacts']=c
 for n in [7,34,113]:
  c=case(n);c['porosity']=[.4+.01*(i%5) for i in range(n)];c['water_face']=[.0001*math.cos(i*.3) for i in range(n+1)];c['water_in']=[.00001*(i%2) for i in range(n)];c['water_out']=[.000005]*n;c['contact']=[.05,.05];values['heterogeneous_'+str(n)]=close_phases(c)
 return values

def write_packet(c,path):
 n=len(c['dz']);rows=[f"{n} {c['reference']:.17g} {c['water_cp']:.17g} {c['gas_cp']:.17g}"]
 def numbers(values):rows.append(' '.join(format(float(v),'.17g') for v in values))
 for key in ['dz','porosity','solid','water0','water1','temperature0']:numbers(c[key])
 if n>1:numbers(c['conductance'])
 for key in ['water_face','gas_face','water_in','water_out','gas_in','gas_out','water_source_t','gas_source_t']:numbers(c[key])
 for w,g in zip(c['water_source_available'],c['gas_source_available']):rows.append(f'{int(w)} {int(g)}')
 for key in ['water_boundary_t','gas_boundary_t']:numbers(c[key])
 for key in ['water_boundary_available','gas_boundary_available']:rows.append(' '.join(str(int(v)) for v in c[key]))
 for key in ['heat_into','contact','contact_t']:numbers(c[key])
 for key in ['heat_available','contact_available']:rows.append(' '.join(str(int(v)) for v in c[key]))
 rows.append(' '.join(str(int(c.get(k,False))) for k in ['phase_change_active','vapor_active','snow_active','macro_active','mechanical_active']))
 path.write_text('\n'.join(rows)+'\n',encoding='ascii')

def execute(exe,c,folder):
 if folder.exists():
  assert json.loads((folder/'input.json').read_text())==c,'Existing input differs: original result cannot be rebound'
 else:
  folder.mkdir(exist_ok=False);(folder/'input.json').write_text(json.dumps(c,indent=2)+'\n',encoding='utf8');write_packet(c,folder/'request.txt')
  process=subprocess.run([str(exe),str(folder/'request.txt'),str(folder/'result.txt')],capture_output=True,timeout=10);(folder/'stdout').write_bytes(process.stdout);(folder/'stderr').write_bytes(process.stderr);assert process.returncode==0,process.stderr
 lines=(folder/'result.txt').read_text().splitlines();header=lines[0].split();status=int(header[1]);assert header[4]=='F','Whole SWAP energy overclaim'
 if status:
  assert header[2:4]==['F','F'] and len(lines)==1
  return dict(status=status,produced=False)
 assert header[2:4]==['T','T'];nodes=[list(map(float,line.split()[2:])) for line in lines if line.startswith('NODE ')]
 return dict(status=0,produced=True,temperature=[v[0] for v in nodes],storage=[v[1] for v in nodes],external=[v[2] for v in nodes],residual=[v[3] for v in nodes],balance=list(map(float,lines[1].split()[1:])))

def build(opt,out):
 out.mkdir(exist_ok=False);compiler=shutil.which('gfortran');assert compiler
 flags=['-'+opt,'-ffree-line-length-none','-fcheck=all','-ffp-contract=off'];exe=out/('energy08.exe' if os.name=='nt' else 'energy08')
 command=[compiler,*flags,*[str(ROOT/p) for p in SOURCES],'-o',str(exe)];start=time.monotonic();r=subprocess.run(command,cwd=out,capture_output=True,timeout=60);(out/'compile.stdout').write_bytes(r.stdout);(out/'compile.stderr').write_bytes(r.stderr);assert r.returncode==0,r.stderr.decode(errors='replace')
 identity=dict(actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),compiler_sha256=H(Path(compiler).read_bytes()),compiler_version=subprocess.check_output([compiler,'--version']).decode().splitlines()[0],sources={p:H((ROOT/p).read_bytes()) for p in SOURCES},command=command,executable_sha256=H(exe.read_bytes()),compile_seconds=time.monotonic()-start)
 (out/'BUILD.json').write_text(json.dumps(identity,indent=2)+'\n',encoding='utf8');return exe,identity

def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--resume',action='store_true');a=p.parse_args();out=a.output.resolve();out.mkdir(exist_ok=a.resume)
 if a.resume:
  identity=json.loads((out/'build/BUILD.json').read_text());exe=out/'build'/('energy08.exe' if os.name=='nt' else 'energy08');assert H(exe.read_bytes())==identity['executable_sha256']
  assert all(H((ROOT/path).read_bytes())==pin for path,pin in identity['sources'].items()),'Changed build source: reuse refused'
 else:exe,identity=build(a.opt,out/'build')
 results={};cases=scenarios()
 for name,c in cases.items():
  reference=oracle.solve(c);actual=execute(exe,c,out/name);assert actual['status']==0,(name,actual)
  error=max(abs(float(t)-v) for t,v in zip(reference['temperature'],actual['temperature']));assert error<=1e-10,(name,error)
  assert max(map(abs,actual['residual']))<=1e-9 and abs(actual['balance'][2])<=1e-9
  rebased=copy.deepcopy(c);rebased['reference']=5.;other=execute(exe,rebased,out/(name+'-gauge'));assert other['status']==0 and max(abs(x-y) for x,y in zip(actual['temperature'],other['temperature']))<=1e-10
  if name=='isothermal_displacement':assert max(abs(v-10.) for v in actual['temperature'])<1e-12
  results[name]=dict(maximum_reference_temperature_difference_K=error,maximum_cell_residual_J_cm2=max(map(abs,actual['residual'])),column_residual_J_cm2=actual['balance'][2],reference_gauge_invariant=True)
 base=cases['rain_irrigation_root_drain'];negatives={}
 attacks=[('water_volume','water1',0,.01,2),('gas_volume','gas_in',0,.01,3)]
 for name,key,index,delta,status in attacks:
  c=copy.deepcopy(base);c[key][index]+=delta;negatives[name]=(c,status)
 for name,key,status in [('missing_liquid_boundary','water_boundary_available',4),('missing_liquid_source','water_source_available',4),('missing_active_gas_source','gas_source_available',4),('missing_heat','heat_available',5),('missing_contact','contact_available',5)]:
  c=copy.deepcopy(cases['reverse_groundwater'] if name=='missing_active_gas_source' else base);c[key]=[False]*len(c[key]);
  if name=='missing_contact':c['contact']=[.1,.1]
  negatives[name]=(c,status)
 for key in ['phase_change_active','vapor_active','snow_active','macro_active','mechanical_active']:
  c=copy.deepcopy(base);c[key]=True;negatives[key]=(c,6)
 refused={}
 for name,(c,status) in negatives.items():
  answer=execute(exe,c,out/('refuse-'+name));assert answer['status']==status,(name,answer);refused[name]=status
 q=dict(status='ACTUAL_E08_SOIL_ENERGY_REFERENCE_LOCAL_COLUMN_GAUGE_AND_REFUSAL_PASS',actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),optimization=a.opt,build=identity,reused_unchanged_build=a.resume,reference_model='E08-REF-v1; original B1 unchanged',cases=results,refusals=refused,complete_energy_for_declared_soil_contract=True,full_swap_energy_complete=False,excluded_tillage_bottom9_model_and_negative_selections=0)
 (out/'RESULT.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(q['status'],a.opt,len(results),'cases',len(refused),'refusals')
if __name__=='__main__':main()
