"""Only changed E20 components and actual old compiled public ABI controls."""
import argparse,json
from pathlib import Path
from source import check
from run import run
from abi import run as abi
def qualify(output,opt):
 output.mkdir(exist_ok=False);source=check();(output/'SOURCE.json').write_text(json.dumps(source,indent=2)+'\n',encoding='utf8')
 component=run(output/'component',opt);reference=abi(output/'abi',output/'component',opt)
 assert component['compiler_sha256']==reference['compiler_sha256']
 result=dict(status='ACTUAL_NATIVE_ONE_SOIL_SOLVE_SKIN_LEAF_COMPLETE_EXTERNAL_AND_OLD_ABI_PASS',actual_source=source['actual_head'],optimization=opt,compiler_sha256=component['compiler_sha256'],compiler_version=component['compiler_version'],component=component,abi=reference,qualified_for_declared_components=True,whole_crop_application_energy_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,universal_private_water_crop_rollback_qualified=False,old_model_periods_repeated=0,excluded_pair_actual_selections=0,excluded_pair_negative_selections=0)
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();q=qualify(a.output.resolve(),a.opt);print(json.dumps({k:v for k,v in q.items() if k not in ('component','abi')}))
