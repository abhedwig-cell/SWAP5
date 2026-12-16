"""Independent finite-water caloric ledger and retained compiled caller checks."""
import argparse,hashlib,io,json,shutil,subprocess,sys,time,zipfile
from decimal import Decimal as D,localcontext
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));H=lambda b:hashlib.sha256(b).hexdigest()
from app.soil_energy21.components import archive
from app.soil_energy24.render_leaf import render,PATH
SOURCES=['src/process/mod_linear_mixture_sensible_storage.f90','src/solver/mod_reference_linear_solver.f90','src/process/mod_soil_energy08.f90','src/process/mod_bare_surface_energy15.f90',PATH,'src/process/mod_pmdirect_swetr0_process.f90','src/process/mod_soil_canopy_energy20.f90']
def observe(body):
 rows=iter(body.decode().splitlines());reports=[];refused={13:1901,14:1901,15:1902,16:1902,17:1901,18:1901,19:1901,20:1902,21:1902,22:1902,23:1902,24:1902,25:1901,26:1901,27:1901,28:1901,29:1901,30:1901,31:1903,32:1903,33:1903,34:1903,35:1904,36:1902}
 with localcontext() as ctx:
  ctx.prec=100;ex=D.from_float;eps=ex(2**-52);cl=ex(4.18);cv=ex(1.819);latent=D(2501)
  def close(value,expected):assert abs(ex(value)-expected)<=128*eps*max(D(1),abs(expected)),(value,str(expected))
  for k in range(1,37):
   h=next(rows).split();assert h[:2]==['FINITE24',str(k)] and len(h)==4;produced=h[3]=='T';assert produced==(k<=12)
   if not produced:
    assert int(h[2])==refused[k];reports.append(dict(case=k,produced=False,status=int(h[2])));continue
   assert int(h[2])==0;v=list(map(float,next(rows).split()));out=list(map(float,next(rows).split()));assert len(v)==18 and len(out)==12
   Q,Hc,Ta,E,Iin,Iv,Tr,S0,S1,T0,lo,hi=map(ex,v[:12]);x=list(map(ex,v[12:14]));withdrawals=list(map(ex,v[14:16]));donors=list(map(ex,v[16:18]));T=ex(out[0]);assert lo<=T<=hi and lo<=T0<=hi and all(lo<=t<=hi for t in donors) and all(D(0)<=a<=b for a,b in zip(x,withdrawals)) and S0>=0 and S1>=0
   root_mass=sum(x,D(0))-E;reservoir_mass=Iin-Iv-(S1-S0);assert abs(root_mass)<=min(D('1e-10'),128*eps*(sum(x,D(0))+E));assert abs(reservoir_mass)<=min(D('1e-10'),128*eps*(Iin+Iv+S0+S1))
   root=cl*sum((a*b for a,b in zip(x,donors)),D(0));air=Hc*(Ta-T);rain=cl*Iin*Tr;intercepted_vapor=Iv*(latent+cv*T);vapor=(E+Iv)*(latent+cv*T);u0=cl*S0*T0;u1=cl*S1*T;du=u1-u0
   residual=Q+air+root+rain-vapor-du;assert abs(residual)<=D('1e-9')
   assert out[4]==float(root_mass) and out[6]==float(reservoir_mass)
   for value,expected in zip(out[1:4],[root,air,vapor]):close(value,expected)
   for value,expected in zip(out[5:],[residual,reservoir_mass,rain,intercepted_vapor,u0,u1,du]):close(value,expected)
   # Independently bracket the complete inventory equation; no production
   # closed-form numerator/denominator or reported residual closes this solve.
   def balance(t):return Q+Hc*(Ta-t)+root+rain-(E+Iv)*(latent+cv*t)-cl*(S1*t-S0*T0)
   left,right=lo,hi;assert balance(left)>=0 and balance(right)<=0
   for _ in range(340):
    mid=(left+right)/2
    if balance(mid)>0:left=mid
    else:right=mid
   reference=(left+right)/2;assert float(reference)==float(T),(k,str(reference),float(T))
   reports.append(dict(case=k,produced=True,leaf_temperature=float(T),independent_temperature_bisection=str(reference),root_water_residual_cm=str(root_mass),canopy_water_residual_cm=str(reservoir_mass),complete_leaf_energy_residual_J_cm2=str(residual),storage_initial_J_cm2=str(u0),storage_final_J_cm2=str(u1),storage_change_J_cm2=str(du),inventory_omission_error_J_cm2=str(residual+du),initial_heat_omission_error_J_cm2=str(residual-u0)))
  assert next(rows,None) is None
 assert reports[1]['leaf_temperature']>reports[0]['leaf_temperature'] and reports[10]['leaf_temperature']>reports[0]['leaf_temperature'];assert reports[5]['leaf_temperature']==18 and reports[6]['leaf_temperature']==15
 assert abs(D(reports[0]['inventory_omission_error_J_cm2']))>D('1e-6') and abs(D(reports[0]['initial_heat_omission_error_J_cm2']))>D('1e-6')
 return reports
def run(output,opt):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT);output.mkdir(exist_ok=False);start=time.monotonic();source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip();compiler=Path(shutil.which('gfortran'));pin=H(compiler.read_bytes());assert pin=='d818d364c3f0a422fc195f80539554d4ea38fdcd719046771233dbac294bc371'
 z,prefix,old,provenance=archive(opt,pin);expected,inverse=render();assert (ROOT/PATH).read_bytes().replace(b'\r\n',b'\n')==expected
 raw=subprocess.check_output(['git','cat-file','blob','a71c5b310f08c3e66dd62c5350146cb8ebf5086f:integration/nomacro-energy22/RAW/ENERGY22_COUPLED_CHECKPOINT01.zip'],cwd=ROOT);assert H(raw)=='03f3d51796a114d60d13d3ef170d41799583133b0f5eb72eebeefe05a66d8204';cz=zipfile.ZipFile(io.BytesIO(raw));assert cz.testzip() is None;cp='local/'+opt+'/coupled/';reused={}
 for path in SOURCES:
  if path==PATH:continue
  if Path(path).stem!='mod_soil_canopy_energy20':
   baseline=subprocess.check_output(['git','cat-file','blob',old['actual_source']+':'+path],cwd=ROOT);assert (ROOT/path).read_bytes().replace(b'\r\n',b'\n')==baseline.replace(b'\r\n',b'\n')
  else:
   baseline=subprocess.check_output(['git','cat-file','blob','85e9215c112a30aea2ebf7242f290da3c96b4fdd:'+path],cwd=ROOT);assert (ROOT/path).read_bytes().replace(b'\r\n',b'\n')==baseline.replace(b'\r\n',b'\n')
  for suffix in ('.o','.mod'):
   name=Path(path).stem+suffix;body=cz.read(cp+name) if Path(path).stem=='mod_soil_canopy_energy20' else z.read(prefix+name);(output/name).write_bytes(body);reused[name]=H(body)
 flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]
 def command(cmd,label):
  commands.append(cmd);q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60);(output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr);assert q.returncode==0,(label,q.stdout,q.stderr);return q.stdout
 command([str(compiler),*flags,'-I',str(output),'-J',str(output),'-c',str(ROOT/PATH)],'compile-leaf')
 command([str(compiler),'-O0',*flags[1:],'-I',str(output),'-J',str(output),'-c',str(ROOT/'tests/nomacro_energy24/leaf_driver.f90')],'compile-neutral-leaf-caller')
 binary=output/'leaf.exe';command([str(compiler),*flags,str(output/'mod_dry_canopy_energy19.o'),str(output/'leaf_driver.o'),'-o',str(binary)],'link-leaf');reports=observe(command([str(binary)],'run-leaf'))
 for name in ('driver.o','fixture.o'):(output/('old_'+name)).write_bytes(z.read(prefix+name))
 objects=[str(output/(Path(p).stem+'.o')) for p in SOURCES];legacy=output/'old-dry-caller.exe';command([str(compiler),*flags,*objects,str(output/'old_driver.o'),str(output/'old_fixture.o'),'-o',str(legacy)],'link-old-dry');old_dry=command([str(legacy)],'run-old-dry');assert old_dry==z.read(prefix+'run.stdout')
 (output/'old_wet_driver.o').write_bytes(cz.read(cp+'coupled_driver.o'));legacy=output/'old-wet-caller.exe';command([str(compiler),*flags,*objects,str(output/'old_wet_driver.o'),str(output/'old_fixture.o'),'-o',str(legacy)],'link-old-wet');old_wet=command([str(legacy)],'run-old-wet');assert old_wet==cz.read(cp+'run-coupled.stdout')
 result=dict(status='ACTUAL_FINITE_CANOPY_WATER_INVENTORY_LEAF_AND_OLD_COMPILED_CALLERS_LOCAL_PASS',actual_source=source,optimization=opt,compiler_sha256=pin,source_inverse=inverse,observations=reports,positive_controls=12,refusal_controls=24,full_input_result_retry_controls=36,zero_storage_matches_old_instantaneous_leaf_exact=True,independent_temperature_reference='100-digit bracketed complete inventory equation',changed_production_units_compiled=1,unchanged_production_dependencies_recompiled=0,reused_production_dependencies=reused,old_compiled_dry_coupled_cases=20,old_compiled_wet_coupled_cases=33,old_dry_complete_outputs_sha256=H(old_dry),old_wet_complete_outputs_sha256=H(old_wet),old_caller_objects_recompiled=0,original_component_archive=provenance,original_wet_coupled_data='a71c5b310f08c3e66dd62c5350146cb8ebf5086f',original_project_periods_executed=0,original_Rutter_application_qualified=False,whole_energy24_qualified=False,whole_SWAP_energy_qualified=False,universal_private_water_crop_rollback_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0,wall_seconds=time.monotonic()-start)
 (output/'COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n');(output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('source_inverse','observations','reused_production_dependencies')}));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
