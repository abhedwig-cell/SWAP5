"""Actual retained E49 caller inverse and predeclared persistent-phase inputs."""
import argparse,hashlib,json,pathlib,re,shutil,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy50.source import check
H=lambda b:hashlib.sha256(b).hexdigest()
def prepare(previous,output):
 scope=check();bm=json.loads((previous/'BUILD.json').read_bytes());assert len(bm['objects'])==101
 output.mkdir(exist_ok=False);case=output/'case';shutil.copytree(previous/'producer-case',case)
 inventory=lambda:{p.relative_to(case).as_posix():H(p.read_bytes())for p in case.rglob('*')if p.is_file()}
 before=inventory();assert before==bm['input_inventory'];p=case/'swap.swp';s=p.read_text(encoding='cp1252')
 assert re.search(r'(?m)^\s*SWTILL\s*=\s*0',s)and re.search(r'(?m)^\s*SWMACRO\s*=\s*0',s)
 assert re.search(r'(?m)^\s*SWBOTB\s*=\s*6',s)
 s,n=re.subn(r'(?m)^(\s*SNOWINCO\s*=\s*)[^!\n]+',r'\g<1>200.0 ',s);assert n==1;p.write_text(s,encoding='cp1252',newline='\n');after=inventory()
 assert set(before)==set(after)and[n for n in before if before[n]!=after[n]]==['swap.swp']
 forcing=output/'energy50.dat';forcing.write_text('ENERGY50_ACTUAL_WATER_PERSISTENT_PHASE_V1\n0\n0 15 15 15 15 15\n15 15\n2\n18000000 25920000 0.15 0.98 5.67e-8 432000 0.01 15\nEXPLICIT_CONTROL_NOT_HISTORICAL_OR_FIELD\n2000 -5 2100 0.015625\n',encoding='ascii',newline='\n')
 emission=output/'emitted';emission.mkdir();generated={};changes={}
 pairs=[('mod_internal_receiver_energy49','mod_persistent_phase_energy50'),('S5EW4901','S5EW5001'),('ENERGY49_ACTUAL_WATER_INTERNAL_LIQUID_SOIL_V1','ENERGY50_ACTUAL_WATER_PERSISTENT_PHASE_V1')]+[(name+'49',name+'50')for name in ['seed','snow','route','attempt','finish','pending_native_probe','native','precheck_native','step','contact','top_donor','solve','skin']];pairs.sort(key=lambda p:len(p[0]),reverse=True)
 for name in ['swap.f90','swap_main.f90','macropore.f90','original_temperature49.f90']:
  b=(previous/name).read_bytes();assert H(b)==bm['generated'][name];s=b.decode()
  for old,new in pairs:
   if old in s:s=s.replace(old,new)
  inverse=s
  for old,new in reversed(pairs):inverse=inverse.replace(new,old)
  assert inverse.encode()==b
  target=name.replace('original_temperature49','original_temperature50');(emission/target).write_bytes(s.encode());generated[target]=H(s.encode());changes[name]=dict(original_sha256=H(b),new_sha256=H(s.encode()),complete_inverse=True,only_explicit_runtime_namespace_and_versioned_outer_record_changed=True)
 meta=dict(status='BEFORE_FIRST_ORIGINAL_WATER_PERSISTENT_PHASE_COMPILE',actual_source=scope['actual_source'],retained_original_build_source=bm['actual_source'],actual_retained_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),original_inputs=before,input_inventory=after,forcing_sha256=H(forcing.read_bytes()),generated=generated,caller_changes=changes,original_water_B1_equations_unchanged=True,manufactured_control_not_measurements=True,maximum_phase_interval_day=.015625,actual_input_SWTILL=0,actual_input_SWBOTB=6,compiler_calls=0,model_calls=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 (output/'PREPARED50.json').write_text(json.dumps(meta,indent=2)+chr(10));print({k:v for k,v in meta.items()if k in ['status','actual_source','compiler_calls','model_calls']});return meta
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--previous',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();prepare(a.previous,a.output)
