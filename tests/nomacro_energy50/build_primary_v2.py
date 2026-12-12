"""Compile only V2 owner, full owner codec and caller; retain all physical objects."""
import argparse,hashlib,json,os,pathlib,shutil,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy50.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
def build(previous,output,opt):
 scope=check();original=(previous/'BUILD.json').read_bytes();pm=json.loads(original);compiler=pathlib.Path(shutil.which('gfortran')or'C:/msys64/ucrt64/bin/gfortran.exe');pin=H(compiler.read_bytes())
 assert pm['compiler_sha256']==pin and pm['optimization']==opt
 for source in pm['sources']:assert git('cat-file','blob',pm['actual_source']+':'+source)==git('cat-file','blob','HEAD:'+source)
 for source in ['src/process/mod_persistent_phase_soil50.f90','app/soil_energy50/phase_codec.f90']:assert git('cat-file','blob',pm['actual_source']+':'+source)==git('cat-file','blob','HEAD:'+source)
 output.mkdir(exist_ok=False);mods={};objects=[];retained={}
 for p in previous.glob('*.mod'):
  if p.name in ['mod_phase_storage_owner50.mod','mod_phase_storage50_codec.mod']:continue
  b=p.read_bytes();assert H(b)==pm['retained_interfaces'][p.name];(output/p.name).write_bytes(b);mods[p.name]=H(b)
 for name,pin_ in pm['objects'].items():
  if name in ['owner50.o','codec50.o','owner_driver50.o']:continue
  b=(previous/name).read_bytes();assert H(b)==pin_;target=output/name;target.write_bytes(b);objects.append(target);retained[name]=pin_
 (output/'RETAINED_V1_BUILD.json').write_bytes(original)
 flags=['-'+opt,'-std=f2008','-ffree-line-length-none','-fno-fast-math','-ffp-contract=off','-J'+str(output),'-I'+str(output)]
 if opt=='O0':flags+=['-g','-fcheck=all','-ffpe-trap=invalid,zero,overflow']
 norm=lambda f:[x for x in f if not x.startswith(('-J','-I'))];assert norm(flags)==norm(pm['flags'])
 sources=['app/soil_energy50/owner_v2.f90','app/soil_energy50/codec_v2.f90','tests/nomacro_energy50/owner_driver_v2.f90']
 meta=dict(status='BEFORE_PRIMARY_PHASE_MASS_V2_COMPILE',actual_source=scope['actual_source'],source_scope=scope,compiler_sha256=pin,optimization=opt,flags=flags,sources={s:H((ROOT/s).read_bytes())for s in sources},retained_products=retained,retained_interfaces=mods,original_retained_BUILD_sha256=H(original),original_retained_container_source=pm['actual_source'],original_v1_failure_data='048ea9c3af837e8d90c80fdb974caae07a22c895',unchanged_component_and_phase_cache_reused=True,original_numerical_bodies_recompiled=False,compiler_executions=0,model_executions=0,qualified=False,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 (output/'BEFORE_COMPILE.json').write_text(json.dumps(meta,indent=2)+chr(10));calls=[]
 def command(args,label):
  argv=list(map(str,args));q=subprocess.run(argv,cwd=output,env={**os.environ,'PATH':str(compiler.parent)+os.pathsep+os.environ.get('PATH','')},capture_output=True,timeout=60)
  (output/(label+'.stdout')).write_bytes(q.stdout);(output/(label+'.stderr')).write_bytes(q.stderr);calls.append(dict(argv=argv,returncode=q.returncode,stdout_sha256=H(q.stdout),stderr_sha256=H(q.stderr)))
  meta.update(status='PRIMARY_MASS_V2_BUILD_PROGRESS'if q.returncode==0 else'PRIMARY_MASS_V2_BUILD_FAILURE_NOT_QUALIFIED',invocations=calls,compiler_executions=len(calls));(output/'BUILD.json').write_text(json.dumps(meta,indent=2)+chr(10));assert q.returncode==0,q.stderr.decode(errors='replace')
 for source,name in zip(sources,['owner50v2.o','codec50v2.o','driver50v2.o']):
  target=output/name;command([compiler,*flags,'-c',ROOT/source,'-o',target],name);objects.append(target)
 exe=output/('owner50-v2.exe'if sys.platform=='win32'else'owner50-v2');command([compiler,*flags,*objects,'-o',exe],'link')
 assert git('rev-parse','HEAD').decode().strip()==meta['actual_source']
 meta.update(status='PRIMARY_MASS_V2_PROBE_LINKED_NOT_QUALIFIED',objects={p.name:H(p.read_bytes())for p in objects},executable_sha256=H(exe.read_bytes()))
 meta['produced_interfaces']={p.name:H(p.read_bytes())for p in output.glob('*.mod')if p.name not in mods}
 (output/'BUILD.json').write_text(json.dumps(meta,indent=2)+chr(10));print({k:meta[k]for k in ['status','actual_source','compiler_executions','model_executions']});return meta
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--previous',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();build(a.previous,a.output,a.opt)
