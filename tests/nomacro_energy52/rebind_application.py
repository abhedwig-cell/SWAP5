"""Input spelling correction with byte-exact existing executable; zero compilation."""
import argparse,hashlib,json,pathlib,shutil,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import daily_host as host,experimental_project as inputs
from tests.nomacro_energy52.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
def rebind(previous,prepared,output):
 scope=check();old=json.loads((previous/'BUILD.json').read_bytes());prep=json.loads((prepared/'PREPARED52.json').read_bytes())
 assert old['status']=='E52_ORIGINAL_WATER_LINKED_NOT_MODEL_QUALIFIED' and old['generated']==prep['generated']
 assert old['input_inventory'].keys()==prep['input_inventory'].keys()
 differences=[]
 for name in old['input_inventory']:
  a=(previous/'producer-case'/name).read_bytes();b=(prepared/'case'/name).read_bytes();assert H(a)==old['input_inventory'][name] and H(b)==prep['input_inventory'][name]
  if a!=b:
   assert name=='283.met' and a.count(b',1000,')==2 and b.count(b',1000.0,')==a.count(b',1000.0,')+2 and a.replace(b',1000,',b',1000.0,')==b;differences.append(name)
 assert differences==['283.met'];output.mkdir(exist_ok=False)
 for name,sha in {**old['objects'],**old['generated'],**old['retained_interfaces'],**{n:v['sha256']for n,v in old['actual_produced_interfaces'].items()}}.items():
  b=(previous/name).read_bytes();assert H(b)==sha;(output/name).write_bytes(b)
 for name in ['energy52-donor','day_kernel']:
  p=host.executable(previous,name);shutil.copyfile(p,output/p.name)
  if sys.platform!='win32':(output/p.name).chmod((output/p.name).stat().st_mode|0o111)
 publisher=previous/('restart_publish.dll'if sys.platform=='win32'else'restart_publish.so');shutil.copyfile(publisher,output/publisher.name)
 assert H(host.executable(output,'energy52-donor').read_bytes())==old['donor_sha256']
 shutil.copytree(prepared/'case',output/'producer-case');assert dict(inputs.inventory(output/'producer-case'))==prep['input_inventory']
 for path in old['sources']:
  if path.endswith('.f90'):assert git('cat-file','blob','HEAD:'+path)==git('cat-file','blob',old['actual_source']+':'+path)
 m={**old,'actual_source':scope['actual_source'],'input_inventory':prep['input_inventory'],'prepared52':prep,'sources':{p:H((ROOT/p).read_bytes())for p in old['sources']},'actual_reused_binary_build_source':old['actual_source'],'original_reused_BUILD_sha256':H((previous/'BUILD.json').read_bytes()),'all_original_compiler_invocations_in_reused_BUILD':old['invocations'],'invocations':[],'compiler_executions':0,'model_executions':0,'input_only_decimal_type_spelling_correction':True}
 (output/'REUSED_BINARY_BUILD.json').write_bytes((previous/'BUILD.json').read_bytes());(output/'BUILD.json').write_bytes((json.dumps(m,indent=2,ensure_ascii=True)+'\n').encode());return m
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['previous','prepared','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 a=p.parse_args();print(rebind(a.previous,a.prepared,a.output)['status'])
