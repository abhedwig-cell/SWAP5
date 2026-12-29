"""Actual public macro successor source/science owner; never project old HEAD."""
import argparse,importlib.util,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,ROOT/path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
source=load('macro_release06_source_owner','tests/macro_release06/source.py')
SEAL='4a4ba11d2080cc40e08c585ab198d1e59b006d20'
METADATA={'integration/macro-release06/'+n for n in('STATUS.json','CONTINUATION_STATE.json','RECOVERY.md','CANONICAL_ADMISSION_RECEIPT.json','CI_CUSTODY.json')}|source.STATUS
def publication_dependencies_unchanged():source.check();return True
def verify(output):
 scope=source.check();assert SEAL!='0'*40,'Actual source seal is not installed';source.git('merge-base','--is-ancestor',SEAL,'HEAD');sealed,current=source.tree(SEAL),source.tree('HEAD');assert set(sealed)-METADATA==set(current)-METADATA
 for name,row in current.items():
  if name in METADATA:continue
  if name=='tests/macro_release06/verify.py':
   normalize=lambda b:re.sub(br"(?m)^SEAL='[0-9a-f]{40}'$",b"SEAL='ACTUAL_ANCHOR'",b);assert normalize(source.blob('HEAD',name))==normalize(source.blob(SEAL,name))
  else:assert row==sealed[name],('Changed sealed qualification dependency',name)
 data=load('macro_release06_original_raw_owner','tests/macro_release06/data.py');science=data.verify(output.parent/(output.stem+'-raw'))
 report=dict(scope='Bounded optional hydraulic-potential-wall-v5 water public registered Andelst application and shared-core verification; no general field, arbitrary source project, macro heat/chemistry or historical scientific equivalence claim.',source=scope,science=science,actual_head=source.git('rev-parse','HEAD').decode().strip(),actual_tree=source.git('rev-parse','HEAD^{tree}').decode().strip(),sealed_source=SEAL,qualified_candidate=True,canonical_admitted=False,MACRO_HISTORICAL_SCIENTIFIC_EQUIVALENCE='NOT_QUALIFIED',compiler_compilations=0,model_calls=0)
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(report,indent=2)+'\n');return report
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(json.dumps(verify(a.output)))
