"""Explicit public E26 liquid-export/private-B1 route; the old default stays literal."""
import argparse,ast,hashlib,json,pathlib,types
from app.soil_energy26 import original_project as previous
from app.soil_energy24.render_original import transform
from app.soil_energy112 import backend
from app.soil_energy112.bridge_source import render as selected_adapter
ROOT=previous.ROOT;MODEL='original-daily-simple-crop-finite-rutter-liquid-export-private-B1-energy112-v1';H=lambda b:hashlib.sha256(b).hexdigest()
SOURCE26_SHA='41a3f9e6090f00b81f7f1783fed0dd6487217e01c0c0fcb260f2fdc559bfb30d'
preflight=previous.preflight;host=previous.host;inputs=previous.inputs

def runtime_sources():
 result=previous.runtime_sources();result.update({p.relative_to(ROOT).as_posix():H(p.read_bytes()) for p in sorted((ROOT/'app/soil_energy112').glob('*.py'))});return result

def functions():
 text=(ROOT/'app/soil_energy26/original_project.py').read_text();assert H(text.encode())==SOURCE26_SHA
 nodes={n.name:n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)};namespace=dict(previous.__dict__);inverses={}
 namespace.update(MODEL=MODEL,runtime_sources=runtime_sources,backend=backend,render_runtime=types.SimpleNamespace(adapter=selected_adapter,native=previous.render_runtime.native,surface=previous.render_runtime.surface,HEADER=previous.render_runtime.HEADER),source_inverses=inverses)
 for name in ['build','identity','run']:
  n=nodes[name];source=('\n'.join(text.splitlines()[n.lineno-1:n.end_lineno])+'\n').encode();pairs=[]
  if name=='build':
   pairs=[
    (' state,si=render_state.render();',' private=backend.prepare(provider,output,compiler,commands)\n state,si=render_state.render();',1),
    ("p.name not in ('macropore.o','headcalc.o','MOD_meteo.o','meteo.o')","p.name not in ('macropore.o','headcalc.o','MOD_meteo.o','meteo.o','temperature.o')",1),
    (" original=[provider/'swap-obj/MOD_cropdevelopment.o' if p.name=='MOD_cropdevelopment.o' else p for p in original]", " original=[provider/'swap-obj/MOD_cropdevelopment.o' if p.name=='MOD_cropdevelopment.o' else p for p in original]\n assert not any(p.name=='temperature.o' for p in original) and (output/'private_b1_temperature.o').is_file()",1),
    (" (output/'BUILD.json').write_text", " private['bridge_object_sha256']=H((output/'energy26_temperature.o').read_bytes())\n result.update(private_B1_rollback=private,selected_public_function_inverses=source_inverses,derived_original_numeric_B1_units_compiled=1,legacy_B1_sources_changed=True,original_archive_or_provider_modified=False,production_default_E26_modified=False)\n backend.validate(output,private)\n assert H((provider/'swap-obj/temperature.o').read_bytes())==private['original_provider_temperature_object_sha256']\n (output/'BUILD.json').write_text",1)]
  elif name=='identity':
   pairs=[
    (" meta=json.loads((bundle/'BUILD.json').read_bytes());assert meta['model']==MODEL and meta['runtime_sources']==runtime_sources()", " meta=json.loads((bundle/'BUILD.json').read_bytes());assert meta['model']==MODEL and meta['runtime_sources']==runtime_sources()\n backend.validate(bundle,meta['private_B1_rollback'])\n assert meta['private_B1_rollback']['compiler_sha256']==meta['compiler_sha256'] and meta['numerical_policy']=='ENERGY17_WATER_CLOSURE_V1'",1),
    (' return binding,project'," binding['build']['private_B1_transaction']=meta['private_B1_rollback']\n return binding,project",1)]
  if pairs:body,inverse=transform(source,pairs,'Explicit private E26 backend composition only; original ENERGY17 water policy, physical equations, flags, native schema and runtime loop literal')
  else:body=source;inverse=dict(complete_inverse=True,original_sha256=H(source),generated_sha256=H(source),changes=[],role='Literal original E26 runtime controller loop')
  inverses[name]=inverse;exec(compile(body,'selected-public112-'+name,'exec'),namespace)
 return namespace

def build(parent,provider,prior,output,opt,producer_case,case,forcing):return functions()['build'](parent,provider,prior,output,opt,producer_case,case,forcing)
def identity(bundle,case,forcing):return functions()['identity'](bundle,case,forcing)
def run(bundle,case,forcing,output,days,*,restart=None,restart_day=0):return functions()['run'](bundle,case,forcing,output,days,restart=restart,restart_day=restart_day)

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--project',type=pathlib.Path,required=True);p.add_argument('--forcing',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--build-bundle',type=pathlib.Path);p.add_argument('--parent-bundle',type=pathlib.Path);p.add_argument('--prior-energy',type=pathlib.Path);p.add_argument('--provider-build',type=pathlib.Path);p.add_argument('--producer-project',type=pathlib.Path);p.add_argument('--opt',choices=['O0','O2'],default='O2');p.add_argument('--days',type=int,default=4);p.add_argument('--restart',type=pathlib.Path);p.add_argument('--restart-day',type=int,default=0);p.add_argument('--build-only',action='store_true');p.add_argument('--private-b1-rollback',action='store_true');a=p.parse_args()
 if a.build_only:
  if not (a.private_b1_rollback and a.parent_bundle and a.provider_build and a.prior_energy and a.producer_project):p.error('This explicit build requires --private-b1-rollback, --parent-bundle, --provider-build, --prior-energy and --producer-project')
  print(json.dumps(build(a.parent_bundle,a.provider_build,a.prior_energy,a.output,a.opt,a.producer_project,a.project,a.forcing)))
 else:
  if not a.build_bundle:p.error('--build-bundle is required')
  print(json.dumps(run(a.build_bundle,a.project,a.forcing,a.output,a.days,restart=a.restart,restart_day=a.restart_day)))
