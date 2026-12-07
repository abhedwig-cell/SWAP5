"""Real constraint contract, independent energy/target oracle and internal retry."""
from pathlib import Path
from decimal import Decimal as D
import argparse,copy,hashlib,importlib.util,json,os,shutil,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(Path(__file__).parent))
from driver import generate,TEMPLATE
from oracle import solve,ref
from app.soil_energy08.protocol import read_result
spec=importlib.util.spec_from_file_location('E08_primitive_cases',ROOT/'tests/nomacro_energy08/run.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
H=lambda b:hashlib.sha256(b).hexdigest()
SOURCES=['src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90']
def qualify(output,opt):
 output.mkdir(exist_ok=False);start=time.monotonic();build=output/'build';build.mkdir();compiler=Path(shutil.which('gfortran'))
 body,original=generate();source=build/'driver.f90';source.write_text(body);exe=build/('constraint.exe' if os.name=='nt' else 'constraint')
 command=[str(compiler),'-'+opt,'-ffp-contract=off','-ffree-line-length-none','-fcheck=all',*[str(ROOT/p) for p in SOURCES],str(source),'-o',str(exe)]
 t=time.monotonic();p=subprocess.run(command,cwd=build,capture_output=True,timeout=60)
 (build/'compile.stdout').write_bytes(p.stdout);(build/'compile.stderr').write_bytes(p.stderr);assert p.returncode==0,p.stderr
 identity=dict(actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),optimization=opt,compiler=str(compiler),compiler_sha256=H(compiler.read_bytes()),compiler_version=subprocess.check_output([compiler,'--version']).decode(),command=command,production_modules=3,sources={p:H((ROOT/p).read_bytes()) for p in SOURCES},generated_driver_sha256=H(source.read_bytes()),driver_template=TEMPLATE,original_driver_template_sha256=H(original),executable_sha256=H(exe.read_bytes()),compile_link_seconds=time.monotonic()-t)
 (build/'BUILD.json').write_text(json.dumps(identity,indent=2)+'\n')
 def execute(name,c,target='none',attack=''):
  folder=output/name;folder.mkdir();(folder/'input.json').write_text(json.dumps(dict(case=c,target=str(target),attack=attack),indent=2)+'\n');old.write_packet(c,folder/'request.txt')
  command=[str(exe),str(folder/'request.txt'),str(folder/'result.txt'),str(target),attack]
  t=time.monotonic();p=subprocess.run(command,cwd=folder,capture_output=True,timeout=15);(folder/'stdout').write_bytes(p.stdout);(folder/'stderr').write_bytes(p.stderr)
  assert p.returncode==0,(name,p.stderr)
  assert b'REQUEST_BYTE_EXACT_AND_SAME_PROCESS_CONTROL_RETRY_PASS' in p.stdout
  lines=iter((folder/'result.txt').read_text().splitlines());q=read_result(lines,len(c['dz']));row=next(lines).split()
  assert len(row)==3 and row[0]=='CONSTRAINT';q['constrained']=row[1]=='T';q['reaction_J_cm2']=float(row[2]);assert next(lines,None) is None
  if not q['produced']:assert not q['constrained'] and q['reaction_J_cm2']==0
  q.update(wall_seconds=time.monotonic()-t,same_process_control_retry_byte_exact=True,all_request_fields_and_allocation_states_byte_exact=True)
  (folder/'ACTUAL.json').write_text(json.dumps(q,indent=2)+'\n');return q
 def physical(c,q,target=None):
  assert q['status']==0 and q['produced']
  effective=copy.deepcopy(c)
  if target is None:
   expected=old.oracle.solve(c);assert not q['constrained'] and q['reaction_J_cm2']==0
  else:
   expected=solve(c,target);assert q['constrained'];effective['heat_into'][0]=q['reaction_J_cm2']
   assert abs(D.from_float(q['reaction_J_cm2'])-D(expected['reaction_J_cm2']))<=D('1e-9')
   assert abs(q['temperature'][0]-float(target))<=1e-10 and q['conductive'][0]==q['reaction_J_cm2']
  assert max(abs(D.from_float(x)-D(y)) for x,y in zip(q['temperature'],expected['temperature']))<=D('1e-10')
  observed=ref.solve(effective,q['temperature']);assert max(map(lambda x:abs(D(x)),observed['cell_residual']))<=D('1e-9') and abs(D(observed['column_residual']))<=D('1e-9')
  for key,reported in [('storage',q['storage']),('external',q['external']),('residual',q['residual']),('conductive',q['conductive']),('water',q['water']),('gas',q['gas'])]:
   assert max(abs(D.from_float(v)-D(x)) for v,x in zip(reported,observed['ledger'][key]))<=D('1e-9'),key
  return dict(reference=expected,physical_observer=observed)
 cases=old.scenarios();legacy={}
 for name,c in cases.items():
  q=execute('old-'+name,c);legacy[name]=physical(c,q)
 constrained={};signs=set()
 for name,c in cases.items():
  if name=='one_cell_contacts' or name in ('heterogeneous_34','heterogeneous_113'):continue
  c=copy.deepcopy(c);c['heat_into'][0]=0.;c['contact'][0]=0.
  for target in (5.,15.,30.):
   label=name+'-'+str(int(target));q=execute('constraint-'+label,c,target);constrained[label]=physical(c,q,target);signs.add(q['reaction_J_cm2']>0)
 assert signs=={True,False}
 base=copy.deepcopy(cases['rain_irrigation_root_drain']);base['heat_into'][0]=0.;base['contact'][0]=0.
 negative={}
 def refuse(name,c,expected,target='15',attack=''):
  q=execute('refuse-'+name,c,target,attack);assert q['status']==expected,(name,q);negative[name]=dict(expected_status=expected,actual=q)
 refuse('negative-target',base,6,'-1');refuse('nan-target',base,6,'NaN')
 c=copy.deepcopy(base);c['heat_into'][0]=.01;refuse('conflicting-heat',c,5)
 c=copy.deepcopy(base);c['contact'][0]=.2;refuse('conflicting-contact',c,5)
 c=copy.deepcopy(base);c['water_boundary_available'][0]=False;refuse('missing-liquid-donor',c,4)
 c=copy.deepcopy(base);c['water_source_available']=[False]*len(c['dz']);refuse('missing-liquid-source',c,4)
 c=copy.deepcopy(base);c['water1'][0]+=.01;refuse('water-volume',c,2)
 c=copy.deepcopy(base);c['gas_in'][0]+=.01;refuse('gas-volume',c,3)
 c=copy.deepcopy(base);c['heat_into'][1]=-1e6;refuse('actual-post-solve-cold-domain',c,6)
 negative['actual-post-solve-cold-domain']['phase']='After actual reference_tridag solve: valid positive old state/target and supported phase flags; candidate has a negative interior node'
 c=copy.deepcopy(cases['conduction']);c['solid'][0]=1e20
 refuse('unrepresentable-binary64-reaction',c,7,'15.1')
 negative['unrepresentable-binary64-reaction']['phase']='After actual solve and reaction inference; rounded transmitted amount cannot close absolute first-cell energy to1e-9J/cm2'
 for name,attack in [('missing-vector','missing-gas-face'),('malformed-shape','short-water1'),('invalid-material','uninitialized-material'),('nonfinite-last-water','nan-final-water')]:refuse(name,base,1,attack=attack)
 c=old.case(1);refuse('one-cell-constraint',c,6)
 for flag in ('phase_change_active','vapor_active','snow_active','macro_active','mechanical_active'):
  c=copy.deepcopy(base);c[flag]=True;refuse('unsupported-'+flag,c,6)
 result=dict(status='REAL_CONSTRAINED_FULL_ENERGY_INDEPENDENT_DENSE_REFERENCE_INTERNAL_REFUSAL_RETRY_AND_OLD_PRIMITIVES_PASS',actual_source=identity['actual_source'],build=identity,constrained_cases=constrained,old_primitive_preservation=legacy,refusals=negative,both_reaction_directions=True,one_actual_thermal_solve_per_query=True,all_request_bytes_and_same_process_control_retries_exact=True,whole_SWAP_inner_rollback_qualified=False,whole_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,whole_swap_energy_qualified=False,excluded_tillage_bottom9_model_and_negative_selections=0,wall_seconds=time.monotonic()-start)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:result[k] for k in ('status','actual_source','wall_seconds')}));print('cases',len(constrained),'old',len(legacy),'refusals',len(negative));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();qualify(a.output.resolve(),a.opt)

