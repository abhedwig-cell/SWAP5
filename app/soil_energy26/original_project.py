"""Opt-in finite Rutter liquid export, with literal prior physics objects.

The compiled producer binding stays intact. A new runtime case association is
explicit and included in native custody; it never relabels the old water proof.
"""
import argparse,contextlib,json,math,os,shutil,subprocess,time
from pathlib import Path
from app.soil_energy24 import original_project as old
from app.soil_energy26 import render_state,render_runtime
ROOT=old.ROOT;H=old.H;host=old.host;inputs=old.inputs
MODEL='original-daily-simple-crop-finite-rutter-liquid-export-energy26-v1'
SOURCES=['app/soil_energy26/canopy_state.f90','app/soil_energy26/integral_witness.f90']

def runtime_sources():
 result=old.runtime_sources()
 result.update({str(p.relative_to(ROOT)).replace('\\','/'):H(p.read_bytes()) for p in sorted((ROOT/'app/soil_energy26').glob('*.py'))})
 return result

def preflight(case,forcing):
 # Reuse the entire old selector and numeric validation without writing inputs.
 lines=forcing.read_text(encoding='ascii').splitlines()
 if len(lines)!=7 or lines[0]!=render_runtime.HEADER or lines[6]!='LIQUID_EXPORT':raise ValueError('Energy26 requires explicit complete seven-row LIQUID_EXPORT contract')
 class PriorForcing:
  def read_text(self,**kwargs):return '\n'.join(['ENERGY24_FINITE_RUTTER_WATER_SIMPLE_CROP_V1',*lines[1:6]])+'\n'
 return old.preflight(case,PriorForcing())

def build(parent,provider,prior,output,opt,producer_case,case,forcing):
 parent,provider,prior,output=map(Path,(parent,provider,prior,output));preflight(case,forcing)
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 previous=json.loads((prior/'BUILD.json').read_bytes());water=json.loads((parent/'BUILD.json').read_bytes())
 assert previous['parent_BUILD']==water and previous['parent_BUILD_sha256']==H((parent/'BUILD.json').read_bytes())
 assert previous['model']==old.MODEL and previous['runtime_sources']==old.runtime_sources()
 compiler=Path(shutil.which('gfortran'));pin=H(compiler.read_bytes())
 assert previous['compiler_sha256']==water['identity']['compiler_sha256']==pin and previous['optimization']==opt
 for p,h in previous['sources'].items():assert H((ROOT/p).read_bytes())==h,p
 for p,h in water['identity']['kernel_sources']:assert H((ROOT/p).read_bytes())==h,p
 for p,h in water['identity']['donor_objects'].items():assert H((provider/'swap-obj'/p).read_bytes())==h,p
 for p,h in water['identity']['donor_generated'].items():assert H((parent/p).read_bytes())==h,p
 before=water['binding']['inputs'];after=dict(inputs.inventory(case))
 assert before=={p:H((producer_case/p).read_bytes()) for p in before}
 assert set(before)==set(after) and {p for p in before if before[p]!=after[p]}<={'swap.swp','maize.crp','283.met'}
 output.mkdir(exist_ok=False);commands=[];reused={}
 # Reuse all old object/module pairs except exactly the four changed units.
 replaced={'canopy_state.o','integral_witness.o','energy24_temperature.o','macropore.o','original_surface.o'}
 for p in sorted(prior.iterdir()):
  if p.suffix in ('.o','.mod') and p.name not in replaced:
   body=p.read_bytes();(output/p.name).write_bytes(body);reused[p.name]=H(body)
 state,si=render_state.render();assert (ROOT/SOURCES[0]).read_bytes().replace(b'\r\n',b'\n')==state
 adapter,ai=render_runtime.adapter();native,ni=render_runtime.native((parent/'macropore.f90').read_bytes());surface,fi=render_runtime.surface()
 (output/'original_surface.f90').write_bytes(surface)
 original_crop=(provider/'swap-selected/MOD_cropdevelopment.f90').read_bytes().replace(b'\r\n',b'\n')
 prior_crop=(parent/'MOD_cropdevelopment.f90').read_bytes().replace(b'\r\n',b'\n')
 assert prior_crop.replace(b'            sicact = 0d0\n            siccap = 0d0\n',b'')==original_crop
 (output/'energy26_temperature.f90').write_bytes(adapter);(output/'macropore.f90').write_bytes(native)
 flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all']
 def command(cmd,label):
  commands.append(cmd);q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60)
  (output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr)
  assert q.returncode==0,(label,q.stderr)
 for p in [*[ROOT/p for p in SOURCES],output/'original_surface.f90',output/'energy26_temperature.f90',output/'macropore.f90']:
  command([str(compiler),*flags,'-I',str(output),'-I',str(parent),'-I',str(provider/'swap-obj'),'-I',str(provider/'ttutil-obj'),'-J',str(output),'-c',str(p)],'compile-'+p.stem)
 original=[parent/p.name if (parent/p.name).exists() else p for p in sorted((provider/'swap-obj').glob('*.o')) if p.name not in ('macropore.o','headcalc.o','MOD_meteo.o','meteo.o')]
 original=[provider/'swap-obj/MOD_cropdevelopment.o' if p.name=='MOD_cropdevelopment.o' else p for p in original]
 extra=[p for p in parent.glob('*.o') if not (provider/'swap-obj'/p.name).exists()]
 donor=output/('energy26-donor.exe' if os.name=='nt' else 'energy26-donor')
 command([str(compiler),'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-Wl,--wrap=__mod_integral_MOD_integral','-Wl,--wrap=__mod_cropdevelopment_MOD_reset_crop','-Wl,--wrap=__mod_cropdevelopment_MOD_cropdevelopment','-o',str(donor),*map(str,original+extra+sorted(output.glob('*.o'))),str(provider/'ttutil-obj/libttutil.a')],'link')
 kernel=host.executable(parent,'day_kernel');assert H(kernel.read_bytes())==previous['kernel_sha256'];shutil.copy2(kernel,output/kernel.name)
 publisher=parent/('restart_publish.dll' if os.name=='nt' else 'restart_publish.so');assert H(publisher.read_bytes())==water['identity']['restart_publisher']['library_sha256'];shutil.copyfile(publisher,output/publisher.name)
 result=dict(actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),model=MODEL,compiler_sha256=pin,optimization=opt,parent_BUILD=water,parent_BUILD_sha256=H((parent/'BUILD.json').read_bytes()),previous_energy_BUILD=previous,previous_energy_BUILD_sha256=H((prior/'BUILD.json').read_bytes()),original_producer_inputs=before,runtime_inputs=after,runtime_sources=runtime_sources(),sources={p:H((ROOT/p).read_bytes()) for p in SOURCES},state_inverse=si,adapter_inverse=ai,native_inverse=ni,surface_inverse=fi,original_crop_object_sha256=H((provider/'swap-obj/MOD_cropdevelopment.o').read_bytes()),prior_immediate_harvest_clear_removed_by_literal_original_object_reuse=True,reused_objects_and_modules=reused,new_units_compiled=5,unmodified_legacy_units_compiled=0,unmodified_modern_physics_units_compiled=0,commands=commands,donor_sha256=H(donor.read_bytes()),kernel_sha256=H(kernel.read_bytes()),numerical_policy=previous['numerical_policy'],runtime_association='Explicit new manufactured calendar/LAI/weather; original compiled producer and water proof retain their original case identity. Generic kernel reads the new project at runtime; no historical water equivalence inferred.')
 (output/'BUILD.json').write_text(json.dumps(result,indent=2)+'\n');return result

def identity(bundle,case,forcing):
 meta=json.loads((bundle/'BUILD.json').read_bytes());assert meta['model']==MODEL and meta['runtime_sources']==runtime_sources()
 for p,h in meta['sources'].items():assert H((ROOT/p).read_bytes())==h
 assert dict(inputs.inventory(case))==meta['runtime_inputs']
 for name,key in [('energy26-donor','donor_sha256'),('day_kernel','kernel_sha256')]:assert H(host.executable(bundle,name).read_bytes())==meta[key]
 water=meta['parent_BUILD'];host.validate_restart_publisher(bundle,water['identity']['restart_publisher'])
 project=inputs.load(case,time_step_policy=water['identity']['time_step_policy'],original_output=True)
 binding=dict(case=project.case,inputs=meta['runtime_inputs'],original_water_reference_parent=water['binding'],case_association=dict(original_producer_inputs=meta['original_producer_inputs'],new_runtime_inputs=meta['runtime_inputs'],role=meta['runtime_association']),build=dict(restart_publisher=water['identity']['restart_publisher'],actual_energy_donor_sha256=meta['donor_sha256'],actual_kernel_sha256=meta['kernel_sha256'],actual_energy_sources=meta['sources'],runtime_sources=meta['runtime_sources'],numerical_policy=meta['numerical_policy']),energy_model=dict(contract=MODEL,forcing_sha256=H(forcing.read_bytes()),build_sha256=H((bundle/'BUILD.json').read_bytes()),native_magic='S5FW2401',additional_heat_native_bytes=8,capacity_and_harvest_phase='LIQUID_EXPORT',native_layout_is_not_model_identity=True))
 return binding,project

def run(bundle,case,forcing,output,days,*,restart=None,restart_day=0):
 preflight(case,forcing);binding,project=identity(bundle,case,forcing);output.mkdir(exist_ok=False)
 receipt=None;origin=None
 if restart:origin=output/'origin';receipt=host.verify_checkpoint(restart,restart_day,binding,origin)
 env={'SWAP5_ENERGY08':'1','SWAP5_ENERGY24':'1','SWAP5_ENERGY26':'1','SWAP5_ENERGY17':'0','SWAP5_ENERGY16':'0','SWAP5_ENERGY08_CONFIG':str(forcing.resolve())};saved={k:os.environ.get(k) for k in env};os.environ.update(env)
 (output/'BINDING.json').write_text(json.dumps(binding,indent=2)+'\n');rows=[];start=time.monotonic()
 try:
  with contextlib.ExitStack() as stack:
   runner=host.DailyHost(stack,host.executable(bundle,'energy26-donor'),host.executable(bundle,'day_kernel'),case,output,[host.ColumnStart('original',restart_day,origin,receipt)],runtime=True,checkpoint_enabled=True,binding=binding,model=project.model,project=project)
   with (output/'daily.jsonl').open('w',encoding='utf8') as journal:
    for day in range(restart_day+1,days+1):
     row=runner.step(1,checkpoint=True);journal.write(json.dumps(row)+'\n');journal.flush();rows.append(row);assert row['committed'] and time.monotonic()-start<180
   runner.close()
 finally:
  for k,v in saved.items():
   if v is None:os.environ.pop(k,None)
   else:os.environ[k]=v
 return dict(accepted_days=len(rows),start_day=restart_day,end_day=days,binding=binding)
