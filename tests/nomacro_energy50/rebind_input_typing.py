"""Reuse literal compiler products after a one-token real-input typing correction."""
import argparse,hashlib,json,pathlib,re,shutil,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import daily_host as host,experimental_project as inputs
from tests.nomacro_energy50.source import check,git
H=lambda b:hashlib.sha256(b).hexdigest()
def rebind(previous,prepared,output):
 scope=check();original=(previous/'BUILD.json').read_bytes();old=json.loads(original);prep=json.loads((prepared/'PREPARED50.json').read_bytes())
 assert dict(inputs.inventory(previous/'producer-case'))==old['input_inventory']
 new=dict(inputs.inventory(prepared/'case'));assert new==prep['input_inventory'];changed=[n for n in new if new[n]!=old['input_inventory'][n]];assert changed==['swap.swp']and set(new)==set(old['input_inventory'])
 before=(previous/'producer-case/swap.swp').read_bytes();after=(prepared/'case/swap.swp').read_bytes()
 corrected,n=re.subn(rb'(?m)^(\s*SNOWINCO\s*=\s*)200 ',rb'\g<1>200.0 ',before);assert n==1 and corrected==after
 for name,pin in old['generated'].items():assert H((previous/name).read_bytes())==pin==prep['generated'][name]and(previous/name).read_bytes()==(prepared/'emitted'/name).read_bytes()
 for name,pin in old['objects'].items():assert H((previous/name).read_bytes())==pin
 for unit in old['sources']:
  if unit.endswith('.f90'):assert git('cat-file','blob','HEAD:'+unit)==git('cat-file','blob',old['actual_source']+':'+unit)
 assert H(host.executable(previous,'energy50-donor').read_bytes())==old['donor_sha256']
 assert H(host.executable(previous,'day_kernel').read_bytes())==old['kernel_sha256'];host.validate_restart_publisher(previous,old['restart_publisher'])
 output.mkdir(exist_ok=False)
 for p in previous.iterdir():
  if p.is_file():shutil.copyfile(p,output/p.name)
 shutil.copytree(prepared/'case',output/'producer-case');(output/'ORIGINAL_COMPILE_BUILD.json').write_bytes(original)
 meta=dict(old);meta['compiled_producer_input_inventory']=old['input_inventory'];meta['input_inventory']=new
 meta['original_compile_prepared50']=old['prepared50'];meta['prepared50']=prep
 meta['runtime_input_typing_binding']=dict(status='EXACT_REAL_LITERAL_TYPING_ONLY_CURRENT_DATA_WITH_ALL_COMPILER_PRODUCTS_LITERAL',actual_binding_source=scope['actual_source'],original_actual_compilation_source=old['actual_source'],original_BUILD_sha256=H(original),original_compiled_input_inventory=old['input_inventory'],actual_runtime_input_inventory=new,only_changed_file='swap.swp',exact_old_token='SNOWINCO = 200',exact_new_token='SNOWINCO = 200.0',semantic_numeric_value_unchanged=True,original_RDDATA_integer_literal_refusal_preserved=True,every_generated_caller_and_object_and_executable_byte_unchanged=True,original_numerical_bodies_recompiled=False,new_compiler_executions=0,new_model_executions=0)
 meta['status']='PERSISTENT_PHASE_ORIGINAL_COMPILER_PRODUCTS_BOUND_TO_CORRECT_REAL_INPUT_NOT_MODEL_QUALIFIED'
 (output/'BUILD.json').write_text(json.dumps(meta,indent=2)+chr(10));assert dict(inputs.inventory(output/'producer-case'))==new
 for name,pin in old['objects'].items():assert H((output/name).read_bytes())==pin
 print(meta['runtime_input_typing_binding']['status']);return meta
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['previous','prepared','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 a=p.parse_args();rebind(a.previous,a.prepared,a.output)
