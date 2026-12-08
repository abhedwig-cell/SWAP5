"""Current native application with exact retained same-compiler legacy objects."""
import argparse,json,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy28.source import check
from tests.nomacro_energy28.reuse import recover
from tests.nomacro_energy28.prepare import prepare
from tests.nomacro_energy28.build import build
from tests.nomacro_energy28.qualify import qualify
def run(output,opt):
    output.mkdir(exist_ok=False)
    source=check();(output/'SOURCE.json').write_text(json.dumps(source,indent=2)+'\n')
    recover(output/'recovered',opt)
    case,forcing,roles=prepare(output/'scenario')
    build(output/'recovered',case,output/'build',opt)
    result=qualify(output/'build',case,forcing,output/'suite')
    result.update(actual_scientific_source=source['actual_head'],optimization=opt,
      compiler_sha256=json.loads((output/'build/BUILD.json').read_bytes())['compiler_sha256'],
      original_legacy_compiles=0,original_kernel_compiles=0,source_preservation=source['status'])
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();run(a.output.resolve(),a.opt)
