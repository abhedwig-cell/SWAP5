"""Explicit public instantaneous-canopy private B1 route; the E22 default stays literal."""
import argparse,ast,hashlib,json,pathlib,types
from app.soil_energy22 import original_project as previous
from app.soil_energy24.render_original import transform
from app.soil_energy110.bridge_source import render as selected_adapter
from app.soil_energy110 import backend
ROOT=previous.ROOT;MODEL='original-daily-simple-crop-instantaneous-interception-private-B1-energy110-v1';H=lambda b:hashlib.sha256(b).hexdigest()
SOURCE22_SHA='c0ed638279033ca8d78f1c4c649552fe897c02e313b78c8de2469ab609cd09bc'
SOURCE_PATHS=previous.SOURCE_PATHS;COMPONENT_PATHS=previous.COMPONENT_PATHS;preflight=previous.preflight;host=previous.host

def runtime_sources():
 result=previous.runtime_sources()
 for package in ['soil_energy110']:
  result.update({p.relative_to(ROOT).as_posix():H(p.read_bytes()) for p in sorted((ROOT/'app'/package).glob('*.py'))})
 return result

def functions():
 # Runtime validates its identity-bound bytes; no Git lookup/source rendering is
 # needed for an already built bundle. Only build() calls the original renderers.
 text=(ROOT/'app/soil_energy22/original_project.py').read_text();assert H(text.encode())==SOURCE22_SHA
 nodes={n.name:n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)};namespace=dict(previous.__dict__);inverses={}
 namespace.update(MODEL=MODEL,runtime_sources=runtime_sources,backend=backend,render=types.SimpleNamespace(adapter=selected_adapter,native=previous.render.native),source_inverses=inverses)
 for name in ['build','identity','run']:
  n=nodes[name];source=('\n'.join(text.splitlines()[n.lineno-1:n.end_lineno])+'\n').encode();pairs=[]
  if name=='build':
   pairs=[
    ("flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]", "flags=['-'+opt,'-ffree-line-length-none','-ffp-contract=off','-fcheck=all'];commands=[]\n    private=backend.prepare(provider,output,compiler,commands)",1),
    ("p.name not in ('macropore.o','headcalc.o','MOD_meteo.o','meteo.o')","p.name not in ('macropore.o','headcalc.o','MOD_meteo.o','meteo.o','temperature.o')",1),
    ("[output/'energy22_temperature.o',output/'macropore.o',output/'headcalc.o',output/'MOD_meteo.o']","[output/'energy22_temperature.o',output/'macropore.o',output/'headcalc.o',output/'MOD_meteo.o',output/'private_b1_temperature.o']",1),
    ('legacy_B1_sources_changed=False','legacy_B1_sources_changed=True',1),
    ("    (output/'BUILD.json').write_text", "    private['bridge_object_sha256']=H((output/'energy22_temperature.o').read_bytes())\n    result.update(private_B1_rollback=private,selected_public_function_inverses=source_inverses,derived_original_numeric_B1_units_compiled=1,original_archive_or_provider_modified=False,production_default_E22_modified=False)\n    backend.validate(output,private)\n    (output/'BUILD.json').write_text",1)]
  elif name=='identity':
   pairs=[
    ("    meta=json.loads((bundle/'BUILD.json').read_bytes());assert meta['model']==MODEL and meta['runtime_sources']==runtime_sources()", "    meta=json.loads((bundle/'BUILD.json').read_bytes());assert meta['model']==MODEL and meta['runtime_sources']==runtime_sources()\n    backend.validate(bundle,meta['private_B1_rollback'])\n    assert meta['private_B1_rollback']['compiler_sha256']==meta['compiler_sha256']",1),
    ('    return result,project',"    result['build']['private_B1_transaction']=meta['private_B1_rollback']\n    return result,project",1)]
  if pairs:body,inverse=transform(source,pairs,'Explicit public instantaneous-canopy private backend composition only; original E22 preflight, physical equations, flags, native schema and runtime loop literal')
  else:body=source;inverse=dict(complete_inverse=True,original_sha256=H(source),generated_sha256=H(source),changes=[],role='Literal original E22 runtime controller loop')
  inverses[name]=inverse;exec(compile(body,'selected-public110-'+name,'exec'),namespace)
 return namespace

def build(parent,provider,output,opt,case,forcing,*,components=None):
 return functions()['build'](parent,provider,output,opt,case,forcing,components=components)

def identity(bundle,case,forcing):return functions()['identity'](bundle,case,forcing)

def run(bundle,case,forcing,output,days,*,restart=None,restart_day=0):
 return functions()['run'](bundle,case,forcing,output,days,restart=restart,restart_day=restart_day)

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--project',type=pathlib.Path,required=True);p.add_argument('--forcing',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--build-bundle',type=pathlib.Path);p.add_argument('--parent-bundle',type=pathlib.Path);p.add_argument('--provider-build',type=pathlib.Path);p.add_argument('--components',type=pathlib.Path);p.add_argument('--opt',choices=['O0','O2'],default='O2');p.add_argument('--days',type=int,default=3);p.add_argument('--restart',type=pathlib.Path);p.add_argument('--restart-day',type=int,default=0);p.add_argument('--build-only',action='store_true');p.add_argument('--private-b1-rollback',action='store_true');a=p.parse_args()
 if a.build_only:
  if not (a.private_b1_rollback and a.parent_bundle and a.provider_build):p.error('This explicit build requires --private-b1-rollback, --parent-bundle and --provider-build')
  print(json.dumps(build(a.parent_bundle,a.provider_build,a.output,a.opt,a.project,a.forcing,components=a.components)))
 else:
  if not a.build_bundle:p.error('--build-bundle is required')
  print(json.dumps(run(a.build_bundle,a.project,a.forcing,a.output,a.days,restart=a.restart,restart_day=a.restart_day)))
