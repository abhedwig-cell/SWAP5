"""Finite interception inventory: independent external ledger and compiled ABI preservation."""
import argparse,hashlib,importlib.util,io,json,shutil,subprocess,sys,time,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));H=lambda b:hashlib.sha256(b).hexdigest()
from app.soil_energy21.components import archive
from app.soil_energy24.render_leaf import render as leaf_source
from app.soil_energy24.render_coupled import render as coupled_source
from tests.nomacro_energy22.coupled import SOURCES,reference as previous_reference
from tests.nomacro_energy24.render_coupled_driver import render as driver_source
from tests.nomacro_energy24.reused import wet_caller

def reference():
 original,parent=previous_reference()[1:];source=original.decode();text=source;changes=[]
 def replace(old,new):
  nonlocal text
  assert text.count(old)==1,(old,text.count(old));text=text.replace(old,new);changes.append(dict(old=old,new=new))
 replace('range(1,34)','range(1,46)');replace("['COUPLED22',str(k)]","['COUPLED24',str(k)]");replace('produced==(k<=9)','produced==(k<=15)')
 replace('(14,15,21,26,27,28,29,30,31,32,33)','(20,21,27,32,33,34,35,36,37,38,39,42,43,44,45)')
 replace('wet=values(6);Iin,Iout,Train=map(ex,wet[:3])','wet=values(12);Iin,Iout,Train=map(ex,wet[:3]);S0,S1,T0=map(ex,wet[6:9]);u0=cl*S0*T0')
 replace('leaf_residual=ql+leaf_air+root+cl*Iin*Train-leaf_vapor','u1=cl*S1*tl;canopy_change=u1-u0\n   leaf_residual=ql+leaf_air+root+cl*Iin*Train-leaf_vapor-canopy_change')
 replace('combined=sum(du)-external','combined=sum(du)+canopy_change-external')
 replace('inter_mass=Iin-Iout','inter_mass=Iin-Iout-(S1-S0)');replace('eps*(Iin+Iout))','eps*(Iin+Iout+S0+S1))')
 replace('close(wet[4],cl*Iin*Train);close(wet[5],Iout*(latent+cv*tl))','close(wet[4],cl*Iin*Train);close(wet[5],Iout*(latent+cv*tl))\n   for value,expected in zip(wet[9:],[u0,u1,canopy_change]):close(value,expected)\n   if k==1:assert abs(canopy_change)>limit and abs(u0)>limit')
 replace('complete_external_residual=str(combined),','complete_external_residual=str(combined),canopy_storage_initial=str(u0),canopy_storage_final=str(u1),canopy_storage_change=str(canopy_change),')
 reverse=text
 for q in reversed(changes):reverse=reverse.replace(q['new'],q['old'])
 assert reverse==source
 ns={};exec(text,ns)
 return ns['observe'],text.encode(),dict(parent=parent,complete_inverse=True,changes=changes,reference_sha256=H(text.encode()))

def run(output,opt,compiled_components=None):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 output.mkdir(exist_ok=False);start=time.monotonic();source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip();compiler=Path(shutil.which('gfortran'));pin=H(compiler.read_bytes())
 z,prefix,old,provenance=archive(opt,pin)
 def retained(ref,path,digest):
  b=subprocess.check_output(['git','cat-file','blob',ref+':'+path],cwd=ROOT);assert H(b)==digest
  a=zipfile.ZipFile(io.BytesIO(b));assert a.testzip() is None;return a
 wet,wp,wet_provenance=wet_caller(opt,pin)
 if compiled_components:
  built=json.loads((compiled_components/'BUILD.json').read_bytes());assert built['compiler_sha256']==pin and built['optimization']==opt
  for path in SOURCES:assert built['sources'][path]==H((ROOT/path).read_bytes())
  report=dict(actual_source=built['actual_source'])
 else:
  leaf=retained('4dad240c4de6123e404ba7925aa7155b2e8d551f','integration/nomacro-energy24/RAW/ENERGY24_LEAF_CHECKPOINT01.zip','ced6d344a420f1407bf4b6d186b1743b6c9a9aa7e3ec265c15ac5a834f2f8f24');lp='local/'+opt+'/leaf/';report=json.loads(leaf.read(lp+'RESULT.json'))
  assert report['actual_source']=='99d83428fec4a0d6d73e0a1beac996e2302cf615' and report['compiler_sha256']==pin and report['optimization']==opt
 inverses={};reused={}
 for path in SOURCES:
  name=Path(path).stem
  if name in ('mod_dry_canopy_energy19','mod_soil_canopy_energy20'):
   expected,inverses[name]=(leaf_source if name=='mod_dry_canopy_energy19' else coupled_source)()
  else:expected=subprocess.check_output(['git','cat-file','blob',old['actual_source']+':'+path],cwd=ROOT)
  assert (ROOT/path).read_bytes().replace(b'\r\n',b'\n')==expected.replace(b'\r\n',b'\n')
  if name=='mod_soil_canopy_energy20' and not compiled_components:continue
  for suffix in ('.o','.mod'):
   key=name+suffix
   if compiled_components:
    b=(compiled_components/key).read_bytes();assert H(b)==built['reused_component_objects'][key]
   else:b=leaf.read(lp+key) if name=='mod_dry_canopy_energy19' else z.read(prefix+key)
   (output/key).write_bytes(b);reused[key]=H(b)
 for original,target in [('fixture.o','fixture.o'),('fixture_energy20.mod','fixture_energy20.mod'),('driver.o','old_driver.o')]: (output/target).write_bytes(z.read(prefix+original))
 (output/'old_wet_driver.o').write_bytes(wet.read(wp+'coupled_driver.o'))
 driver,driver_identity=driver_source();(output/'coupled_driver.f90').write_bytes(driver);observe,oracle,oracle_identity=reference();(output/'REFERENCE_OBSERVER.py').write_bytes(oracle)
 flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]
 def command(cmd,label):
  commands.append(cmd);q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60);(output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr);assert q.returncode==0,(label,q.stdout,q.stderr);return q.stdout
 if not compiled_components:command([str(compiler),*flags,'-I',str(output),'-J',str(output),'-c',str(ROOT/SOURCES[-1])],'compile-coupled')
 command([str(compiler),'-O0',*flags[1:],'-I',str(output),'-J',str(output),'-c',str(output/'coupled_driver.f90')],'compile-neutral-caller')
 objects=[str(output/(Path(p).stem+'.o')) for p in SOURCES]
 def linkrun(caller,label):
  binary=output/(label+'.exe');command([str(compiler),*flags,*objects,str(output/'fixture.o'),str(output/caller),'-o',str(binary)],'link-'+label);return command([str(binary)],'run-'+label)
 observations=observe(linkrun('coupled_driver.o','coupled'))
 dry_out=linkrun('old_driver.o','old-dry');assert dry_out==z.read(prefix+'run.stdout')
 wet_out=linkrun('old_wet_driver.o','old-wet');assert wet_out==wet.read(wp+'run-coupled.stdout')
 result=dict(status='FINITE_CANOPY_COUPLED_LOCAL_PASS',actual_source=source,compiler_sha256=pin,optimization=opt,source_inverses=inverses,driver_identity=driver_identity,independent_reference_inverse=oracle_identity,observations=observations,positive_controls=15,refusal_controls=30,full_input_result_retry_controls=45,late_leaf_refusals_after_actual_soil=15,changed_production_units_compiled=1,reused_leaf_actual_source=report['actual_source'],reused_dependency_bytes=reused,old_compiled_dry_cases=20,old_compiled_wet_cases=33,old_dry_stdout_sha256=H(dry_out),old_wet_stdout_sha256=H(wet_out),old_caller_objects_recompiled=0,original_component_archive=provenance,original_project_periods_executed=0,original_Rutter_application_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_pair_actual_selections=0,wall_seconds=time.monotonic()-start)
 result['retained_wet_caller']=wet_provenance
 if compiled_components:result.update(changed_production_units_compiled=0,reused_actual_component_BUILD_sha256=H((compiled_components/'BUILD.json').read_bytes()))
 (output/'COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n');(output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('source_inverses','driver_identity','independent_reference_inverse','observations','reused_dependency_bytes')}));return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
