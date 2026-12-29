"""Bind only new controlled phase input to actual retained warm-water inputs."""
import argparse,hashlib,json,pathlib,re,shutil,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy49.source import check
H=lambda b:hashlib.sha256(b).hexdigest()
def prepare(previous,recovered,output):
 scope=check();bm=json.loads((previous/'BUILD.json').read_bytes());record=json.loads((recovered/'RECOVERED.json').read_bytes())
 from tests.nomacro_energy49.retain_native_products import ROWS
 assert (record['original_artifact_id'],record['original_zip_sha256'])in[(row[0],row[1])for row in ROWS]
 output.mkdir(exist_ok=False);case=output/'case';shutil.copytree(previous/'producer-case',case)
 before={p.relative_to(case).as_posix():H(p.read_bytes())for p in case.rglob('*')if p.is_file()};assert before==bm['input_inventory']
 p=case/'swap.swp';s=p.read_text(encoding='cp1252');assert re.search(r'(?m)^\s*SWTILL\s*=\s*0',s)and re.search(r'(?m)^\s*SWMACRO\s*=\s*0',s)
 s,n=re.subn(r'(?m)^(\s*SNOWINCO\s*=\s*)[^!\n]+',r'\g<1>0.001 ',s);assert n==1;p.write_text(s,encoding='cp1252',newline='\n');after={p.relative_to(case).as_posix():H(p.read_bytes())for p in case.rglob('*')if p.is_file()};assert set(before)==set(after)and[n for n in before if before[n]!=after[n]]==['swap.swp']
 forcing=output/'energy49.dat';forcing.write_text('ENERGY49_ACTUAL_WATER_INTERNAL_LIQUID_SOIL_V1\n0\n0 15 15 15 15 15\n15 15\n2\n18000000 25920000 0.15 0.98 5.67e-8 432000 0.01 15\nEXPLICIT_CONTROL_NOT_HISTORICAL_OR_FIELD\n0.01 -5 2100 0.001\n',encoding='ascii',newline='\n')
 emission=output/'emitted';emission.mkdir();changes={};generated={}
 pairs=[('mod_warm_bare_energy47','mod_internal_receiver_energy49'),('S5EW4701','S5EW4901'),('ENERGY47_ACTUAL_WATER_WARM_BARE_ATMOSPHERE_V1','ENERGY49_ACTUAL_WATER_INTERNAL_LIQUID_SOIL_V1')]+[(name+'47',name+'49')for name in ['seed','snow','route','finish','pending_native_probe','native','precheck_native','step','contact','top_donor','solve','skin']];pairs.sort(key=lambda p:len(p[0]),reverse=True)
 for name in ['swap.f90','swap_main.f90','macropore.f90','original_temperature47.f90']:
  b=(recovered/name).read_bytes();assert H(b)==(record['members'].get('emitted/'+name)or record['members'].get('build/'+name));assert b.replace(b'\r\n',b'\n')==(previous/name).read_bytes().replace(b'\r\n',b'\n');s=b.decode();edits=[]
  for old,new in pairs:
   if old in s:s=s.replace(old,new)
  if name=='swap.f90':
   edits=[('only:snow49,route49,finish49,pending_native_probe49','only:snow49,route49,finish49,pending_native_probe49,attempt49'),
    ('         if (.NOT.fldecdt) call SoilWater(2)','         if (.NOT.fldecdt) call attempt49()\n         if (.NOT.fldecdt) call SoilWater(2)'),
    ("!     update time-integrated vars (mainly used for output)\n      call integral(3)\n\n!     calculate SoilTemperature rate/state variables\n      if (swhea > 0) call SoilTemperature(2)","!     Accept the same phase/thermal endpoint before original snow integrals.\n      if (swhea > 0) call SoilTemperature(2)\n\n!     update time-integrated vars (mainly used for output)\n      call integral(3)")]
   for old,new in edits:assert s.count(old)==1,(name,old);s=s.replace(old,new,1)
  inverse=s
  for old,new in reversed(edits):assert inverse.count(new)==1;inverse=inverse.replace(new,old,1)
  for old,new in reversed(pairs):inverse=inverse.replace(new,old)
  assert inverse.encode()==b
  target=name.replace('original_temperature47','original_temperature49');(emission/target).write_bytes(s.encode());generated[target]=H(s.encode());changes[name]=dict(original_sha256=H(b),new_sha256=H(s.encode()),complete_inverse=True,anchored_edits=edits)
 meta=dict(status='BEFORE_FIRST_ORIGINAL_WATER_INTERNAL_LIQUID_APPLICATION_COMPILE',actual_source=scope['actual_source'],retained_original_build_source=bm['actual_source'],actual_retained_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),recovered_native_source=record,original_inputs=before,input_inventory=after,forcing_sha256=H(forcing.read_bytes()),generated=generated,caller_changes=changes,original_water_B1_equations_unchanged=True,manufactured_control_not_measurements=True,compiler_calls=0,model_calls=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 (output/'PREPARED49.json').write_text(json.dumps(meta,indent=2)+'\n');print({k:v for k,v in meta.items()if k in ['status','actual_source','compiler_calls','model_calls']})
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['previous','recovered','output']:p.add_argument('--'+n,type=pathlib.Path,required=True)
 a=p.parse_args();prepare(a.previous,a.recovered,a.output)
