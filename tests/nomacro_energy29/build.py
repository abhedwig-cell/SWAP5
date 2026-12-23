"""Compile only the new affected owner/callers; reuse actual E28 objects."""
import argparse,hashlib,json,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy29 import render
from tests.nomacro_energy28 import application as old
H=lambda b:hashlib.sha256(b).hexdigest()

def build(previous,case,forcing,provider,output):
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all'],cwd=ROOT)
 old.binding_for(previous,case.parent/'original-case',case.parent/'original-energy28.dat')
 before=json.loads((previous/'BUILD.json').read_bytes())
 compiler=pathlib.Path(shutil.which('gfortran'));pin=H(compiler.read_bytes())
 assert pin==before['compiler_sha256'] and before['optimization'] in ('O0','O2')
 opt=before['optimization']
 output.mkdir(exist_ok=False)
 for p in previous.glob('*.mod'):shutil.copyfile(p,output/p.name)
 for name in ('swap','swap_main','macropore'):
  (output/(name+'.f90')).write_bytes(render.owner((previous/(name+'.f90')).read_bytes()))
 b,transformation=render.temperature((previous/'original_temperature28.f90').read_bytes())
 (output/'original_temperature29.f90').write_bytes(b)
 runtime,proof=render.runtime((ROOT/'app/soil_energy28/runtime.f90').read_bytes())
 assert runtime==(ROOT/'app/soil_energy29/runtime.f90').read_bytes().replace(b'\r\n',b'\n')
 (output/'TRANSFORMATIONS.json').write_text(json.dumps(dict(temperature=transformation,runtime=proof),indent=2)+'\n')
 inputs=dict(old.inputs.inventory(case))
 sources={p:H((ROOT/p).read_bytes()) for p in ['app/soil_energy29/runtime.f90','tests/nomacro_energy29/build.py','tests/nomacro_energy29/render.py','tests/nomacro_energy29/application.py']}
 generated={p.name:H(p.read_bytes()) for p in output.glob('*.f90')}
 meta=dict(status='BEFORE_COMPILE_EXPLICIT_CONTACT_OWNER',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),compiler_sha256=pin,optimization=opt,sources=sources,generated=generated,input_inventory=inputs,restart_publisher=before['restart_publisher'],runtime_sources=before['runtime_sources'],original_E28_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),original_E28_actual_compiled_source=before['actual_source'],original_E28_recovery_provenance=before['original_recovery_provenance'],old_model_periods_repeated=0,original_provider_recompiled=False,default_B1_source_changed=False,whole_SWAP_energy_qualified=False)
 (output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2)+'\n');commands=[]
 def command(cmd,label):
  commands.append(list(map(str,cmd)));q=subprocess.run(cmd,cwd=output,capture_output=True,timeout=60)
  (output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr)
  (output/'COMMANDS.json').write_text(json.dumps(commands,indent=2)+'\n')
  assert q.returncode==0,(label,q.returncode,q.stderr.decode(errors='replace'))
 includes=['-I',str(output),'-I',str(provider/'build/swap-obj'),'-I',str(provider/'build/ttutil-obj'),'-J',str(output)]
 flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all']
 command([str(compiler),*flags,*includes,'-c',str(ROOT/'app/soil_energy29/runtime.f90')],'runtime')
 # These callers retain the actual original donor compilation profile.
 recovery_path=next((p for p in (previous.parent/'REUSED.json',provider.parent/'REUSED.json') if p.exists() and H(p.read_bytes())==before['original_recovery_sha256']),None)
 assert recovery_path is not None
 recovery=json.loads(recovery_path.read_bytes())
 assert recovery['compiler_sha256']==pin
 donor_flags=recovery['original_parent_BUILD']['identity']['donor_flags']
 for name in ('macropore','swap','swap_main','original_temperature29'):
  command([str(compiler),*donor_flags,*includes,'-c',str(output/(name+'.f90'))],name)
 replaced={'runtime.o','macropore.o','swap.o','swap_main.o','original_temperature28.o'}
 objects=[];reused={}
 for name,sha in before['objects'].items():
  if name in replaced:continue
  candidates=[previous/name,provider/'build/swap-obj'/name]
  p=next((p for p in candidates if p.exists() and H(p.read_bytes())==sha),None);assert p is not None,name
  objects.append(p);reused[name]=dict(sha256=sha,original_path=str(p),original_link_receipt_source=before['actual_source'],unit_compilation_identity_preserved_in_original_receipts=True)
 objects.extend(output/n for n in ('runtime.o','macropore.o','swap.o','swap_main.o','original_temperature29.o'))
 assert len({p.name for p in objects})==len(objects)
 donor=old.host.executable(output,'energy29-donor')
 command([str(compiler),'-Wl,--wrap=__mod_soiltemperature_MOD_soiltemperature','-o',str(donor),*map(str,objects),str(provider/'build/ttutil-obj/libttutil.a')],'link')
 kernel=old.host.executable(previous,'day_kernel');shutil.copy2(kernel,output/kernel.name)
 publisher=previous/('restart_publish.dll' if sys.platform=='win32' else 'restart_publish.so');shutil.copyfile(publisher,output/publisher.name)
 meta.update(status='NEW_CONTACT_OWNER_LINKED_NOT_MODEL_QUALIFIED',commands=commands,actual_donor_flags=donor_flags,reused_objects=reused,objects={p.name:H(p.read_bytes()) for p in objects},donor_sha256=H(donor.read_bytes()),kernel_sha256=H(kernel.read_bytes()),kernel_recompiled=False,compiler_executions=len(commands),model_executions=0)
 (output/'BUILD.json').write_text(json.dumps(meta,indent=2)+'\n')
 print(json.dumps({k:meta[k] for k in ('status','actual_source','compiler_executions','model_executions')}));return meta
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for k in ('previous','case','forcing','provider','output'):p.add_argument('--'+k,type=pathlib.Path,required=True)
 a=p.parse_args();build(a.previous,a.case,a.forcing,a.provider,a.output)
