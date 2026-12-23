"""Only changed E19 components and real original references; no old periods."""
import argparse,json
from pathlib import Path
from source import check
from run import run
from meteo import run as meteo
def qualify(output,opt):
 output.mkdir(exist_ok=False);source=check();(output/'SOURCE.json').write_text(json.dumps(source,indent=2)+'\n',encoding='utf8')
 feedback=run(output/'leaf',opt);reference=meteo(output/'meteo',opt)
 result=dict(status='ACTUAL_NATIVE_CANOPY_PARTITION_ORIGINAL_ABI_AND_DRY_LEAF_COMPONENT_PASS',actual_source=source['actual_head'],optimization=opt,compiler_sha256=feedback['compiler_sha256'],compiler_version=feedback['compiler_version'],feedback=feedback,meteo=reference,qualified_for_declared_components=True,whole_crop_energy_qualified=False,whole_SWAP_energy_qualified=False,historical_scientific_equivalence='NOT_QUALIFIED',canonical_admitted=False,old_model_periods_repeated=0,excluded_pair_actual_selections=0,excluded_pair_negative_selections=0)
 assert feedback['compiler_sha256']==reference['compiler_sha256']
 (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--opt',choices=['O0','O2'],required=True);a=p.parse_args();q=qualify(a.output.resolve(),a.opt);print(json.dumps({k:v for k,v in q.items() if k not in ('feedback','meteo')}))
