"""Bounded original top4 integration and explicit reuse of unchanged local primitives."""
from pathlib import Path
import argparse,json,subprocess,sys,time,hashlib,importlib.util
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(Path(__file__).parent))
from app.soil_energy08 import original_project as model
from fixture import create
from application import run as application
spec=importlib.util.spec_from_file_location('energy12_primitive',ROOT/'tests/nomacro_energy12/run.py');primitive_module=importlib.util.module_from_spec(spec);spec.loader.exec_module(primitive_module)
primitive=primitive_module.qualify
from driver import generate
H=lambda b:hashlib.sha256(b).hexdigest()
def run(output,opt,provider=None,primitive_report=None):
 output.mkdir(exist_ok=False);start=time.monotonic();commands=[]
 def call(script,*args):
  command=[sys.executable,'-B',str(ROOT/script),*map(str,args)];commands.append(command);subprocess.run(command,cwd=ROOT,check=True,timeout=900)
 if primitive_report:
  primitive_report=primitive_report.resolve();p=json.loads(primitive_report.read_text());assert p['build']['optimization']==opt
  assert p['status']=='REAL_CONSTRAINED_FULL_ENERGY_INDEPENDENT_DENSE_REFERENCE_INTERNAL_REFUSAL_RETRY_AND_OLD_PRIMITIVES_PASS'
  assert all(H((ROOT/n).read_bytes())==pin for n,pin in p['build']['sources'].items())
  body,_=generate();assert body== (primitive_report.parent/'build/driver.f90').read_text()
  assert H((primitive_report.parent/'build'/('constraint.exe' if sys.platform=='win32' else 'constraint')).read_bytes())==p['build']['executable_sha256']
  primitive_identity=dict(reused=True,actual_source=p['actual_source'],report_sha256=H(primitive_report.read_bytes()),path=str(primitive_report),all_compiled_source_and_generated_driver_bytes_exact=True)
 else:
  p=primitive(output/'primitive',opt);primitive_identity=dict(reused=False,actual_source=p['actual_source'],report_sha256=H((output/'primitive/RESULT.json').read_bytes()))
 reused=provider is not None
 if provider is None:
  provider=output/'provider';call('tools/solute/run_water.py','--no-macro-release','--prepare-sources','--reference-work',provider)
 else:provider=provider.resolve()
 case,forcing=create(output/'control')
 call('tools/solute/run_original_project.py','--project',case,'--reference-work',provider,'--build-only','--kernel-opt',opt,'--donor-opt',opt,'--output',output/'parent')
 model.preflight(case,forcing);model.build(output/'parent',provider/'build',output/'energy',opt,case)
 result=application(output/'energy',case,forcing,output/'application')
 report=dict(status='TOP4_CONSTRAINT_REACTION_REAL_FULL_ENERGY_PORTABLE_PASS',actual_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),optimization=opt,primitive_evidence=primitive_identity,original_provider_reused=reused,provider=str(provider),commands=commands,application=result,wall_seconds=time.monotonic()-start,whole_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,excluded_tillage_bottom9_model_and_negative_selections=0)
 (output/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n');print(report['status'])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);p.add_argument('--provider',type=Path);p.add_argument('--primitive-report',type=Path);a=p.parse_args();run(a.output.resolve(),a.opt,a.provider,a.primitive_report)

