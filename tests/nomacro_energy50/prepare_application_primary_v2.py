"""Same actual V1 real-valued inputs; explicit primary-mass native/caller identity."""
import argparse,hashlib,json,pathlib,re,shutil,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'app/hybrid_water'))
import experimental_project as inputs
from tests.nomacro_energy50.source import check
H=lambda b:hashlib.sha256(b).hexdigest()
def prepare(previous,output):
 scope=check();bm=json.loads((previous/'BUILD.json').read_bytes());assert len(bm['objects'])==101
 output.mkdir(exist_ok=False);case=output/'case';shutil.copytree(previous/'producer-case',case)
 actual=dict(inputs.inventory(case));assert actual==bm['input_inventory'];selected=inputs.switches((case/'swap.swp').read_text(encoding='cp1252'));assert selected['SWTILL']==selected['SWMACRO']==0 and selected['SWBOTB']==6
 forcing=output/'energy50v2.dat';forcing.write_text('ENERGY50_ACTUAL_WATER_PERSISTENT_PHASE_PRIMARY_MASS_V2\n0\n0 15 15 15 15 15\n15 15\n2\n18000000 25920000 0.15 0.98 5.67e-8 432000 0.01 15\nEXPLICIT_CONTROL_NOT_HISTORICAL_OR_FIELD\n2000 -5 2100 0.015625\n',encoding='ascii',newline='\n')
 emission=output/'emitted';emission.mkdir();generated={};changes={}
 pairs=[('mod_persistent_phase_energy50','mod_primary_phase_energy50_v2'),('S5EW5001','S5EW5002'),('ENERGY50_ACTUAL_WATER_PERSISTENT_PHASE_V1','ENERGY50_ACTUAL_WATER_PERSISTENT_PHASE_PRIMARY_MASS_V2')]+[(name+'50',name+'50_v2')for name in ['seed','snow','route','attempt','finish','pending_native_probe','native','precheck_native','step','contact','top_donor','solve','skin']];pairs.sort(key=lambda p:len(p[0]),reverse=True)
 for name in ['swap.f90','swap_main.f90','macropore.f90','original_temperature50.f90']:
  b=(previous/name).read_bytes();assert H(b)==bm['generated'][name];s=b.decode()
  mapping=dict(pairs);s=re.sub(r'\b[A-Za-z_]\w*\b',lambda m:mapping.get(m[0],m[0]),s)
  reverse={v:k for k,v in pairs};assert len(reverse)==len(mapping)
  inverse=re.sub(r'\b[A-Za-z_]\w*\b',lambda m:reverse.get(m[0],m[0]),s)
  assert inverse.encode()==b
  public=re.search(r'(?m)^ public::(.*)$',(ROOT/'app/soil_energy50/runtime_v2.f90').read_text())[1].split(',')
  for row in re.findall(r'(?mi)^\s*use mod_primary_phase_energy50_v2,only:(.*)$',s):assert set(row.split(','))<=set(public)
  target=name.replace('original_temperature50','original_temperature50v2');(emission/target).write_bytes(s.encode());generated[target]=H(s.encode());changes[name]=dict(original_sha256=H(b),new_sha256=H(s.encode()),complete_inverse=True,only_explicit_runtime_namespace_and_versioned_outer_record_changed=True)
 meta=dict(status='BEFORE_PRIMARY_PHASE_MASS_V2_ORIGINAL_WATER_COMPILE',actual_source=scope['actual_source'],retained_original_build_source=bm['actual_source'],actual_retained_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),input_inventory=actual,original_inputs=actual,all_original_control_input_bytes_literal=True,forcing_sha256=H(forcing.read_bytes()),generated=generated,caller_changes=changes,original_water_B1_equations_unchanged=True,manufactured_control_not_measurements=True,maximum_phase_interval_day=.015625,actual_input_SWTILL=0,actual_input_SWBOTB=6,compiler_calls=0,model_calls=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 (output/'PREPARED50V2.json').write_text(json.dumps(meta,indent=2)+chr(10));print({k:v for k,v in meta.items()if k in ['status','actual_source','compiler_calls','model_calls']});return meta
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--previous',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();prepare(a.previous,a.output)
