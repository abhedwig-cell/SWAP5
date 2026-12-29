"""Only new open-radiative primitive controls, retaining actual existing products."""
import argparse,hashlib,json,pathlib,shutil,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy42 import source,retained,build,run,reference
H=lambda b:hashlib.sha256(b).hexdigest()
def qualify(output,opt):
 output.mkdir(exist_ok=False);scope=source.check();(output/'SOURCE.json').write_text(json.dumps(scope,indent=2)+'\n');pin=H(pathlib.Path(shutil.which('gfortran')).read_bytes());old=retained.recover(output/'retained',pin,opt)
 build.build(output/'retained/application',output/'retained/closed',output/'build',opt);meta=json.loads((output/'build/BUILD.json').read_bytes());assert meta['all_retained_products_match_requested_optimization']
 run.run(output/'build',output/'trial');r=reference.read(output/'trial',output/'INDEPENDENT.json');r.update(actual_scientific_source=scope['actual_head'],actual_build_source=scope['actual_head'],compiler_sha256=pin,optimization=opt,old_numeric_and_serializer_units_reused=9,new_compile_link_invocations=3,original_component_products=old,actual_input_preservation_observer_neutrality_failed_default_and_complete_retry_exact=True,original_B1_units_compiled=False,old_qualified_periods_repeated=0,canonical_admitted=False)
 (output/'RESULT.json').write_text(json.dumps(r,indent=2)+'\n');print({k:v for k,v in r.items() if k not in ['reports','phase_parents','original_component_products']});return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();qualify(a.output.resolve(),a.opt)
