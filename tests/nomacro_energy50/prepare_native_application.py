"""Direct current V2 callers from actual retained E47 source; no old owner run."""
import argparse,hashlib,json,pathlib,re,shutil,sys
ROOT=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from tests.nomacro_energy50.source import check
H=lambda b:hashlib.sha256(b).hexdigest()

def prepare(previous,view,output):
 scope=check();bm=json.loads((previous/'BUILD.json').read_bytes());assert len(bm['objects'])==95
 output.mkdir(exist_ok=False);case=output/'case';shutil.copytree(previous/'producer-case',case)
 inventory=lambda:{p.relative_to(case).as_posix():H(p.read_bytes())for p in case.rglob('*')if p.is_file()}
 before=inventory();assert before==bm['input_inventory'];p=case/'swap.swp';s=p.read_text(encoding='cp1252')
 for key,value in [('SWTILL',0),('SWMACRO',0),('SWBOTB',6)]:assert re.search(r'(?m)^\s*'+key+r'\s*=\s*'+str(value)+r'\s*(?:!|$)',s)
 s,n=re.subn(r'(?m)^(\s*SNOWINCO\s*=\s*)[^!\n]+',r'\g<1>200.0 ',s);assert n==1;p.write_text(s,encoding='cp1252',newline='\n');after=inventory()
 assert set(before)==set(after)and[n for n in before if before[n]!=after[n]]==['swap.swp']
 forcing=output/'energy50v2.dat';forcing.write_text('ENERGY50_ACTUAL_WATER_PERSISTENT_PHASE_PRIMARY_MASS_V2\n0\n0 15 15 15 15 15\n15 15\n2\n18000000 25920000 0.15 0.98 5.67e-8 432000 0.01 15\nEXPLICIT_CONTROL_NOT_HISTORICAL_OR_FIELD\n2000 -5 2100 0.015625\n',encoding='ascii',newline='\n')
 emission=output/'emitted';emission.mkdir();generated={};changes={}
 mapping=dict([('mod_warm_bare_energy47','mod_primary_phase_energy50_v2'),('S5EW4701','S5EW5002'),('ENERGY47_ACTUAL_WATER_WARM_BARE_ATMOSPHERE_V1','ENERGY50_ACTUAL_WATER_PERSISTENT_PHASE_PRIMARY_MASS_V2')]+[(name+'47',name+'50_v2')for name in ['seed','snow','route','finish','pending_native_probe','native','precheck_native','step','contact','top_donor','solve','skin']])
 reverse={v:k for k,v in mapping.items()};assert len(reverse)==len(mapping)
 for name in ['swap.f90','swap_main.f90','macropore.f90','original_temperature47.f90']:
  b=(previous/name).read_bytes();pin=view['files']['application/'+name];assert H(b)==pin['sha256'];s=re.sub(r'\b[A-Za-z_]\w*\b',lambda m:mapping.get(m[0],m[0]),b.decode());edits=[]
  if name=='swap.f90':
   edits=[('only:snow50_v2,route50_v2,finish50_v2,pending_native_probe50_v2','only:snow50_v2,route50_v2,finish50_v2,pending_native_probe50_v2,attempt50_v2'),('         if (.NOT.fldecdt) call SoilWater(2)','         if (.NOT.fldecdt) call attempt50_v2()\n         if (.NOT.fldecdt) call SoilWater(2)'),('!     update time-integrated vars (mainly used for output)\n      call integral(3)\n\n!     calculate SoilTemperature rate/state variables\n      if (swhea > 0) call SoilTemperature(2)','!     Accept the same phase/thermal endpoint before original snow integrals.\n      if (swhea > 0) call SoilTemperature(2)\n\n!     update time-integrated vars (mainly used for output)\n      call integral(3)')]
   for a,c in edits:assert s.count(a)==1;s=s.replace(a,c,1)
  inverse=s
  for a,c in reversed(edits):assert inverse.count(c)==1;inverse=inverse.replace(c,a,1)
  inverse=re.sub(r'\b[A-Za-z_]\w*\b',lambda m:reverse.get(m[0],m[0]),inverse);assert inverse.encode()==b
  public=re.search(r'(?m)^ public::(.*)$',(ROOT/'app/soil_energy50/runtime_v2.f90').read_text())[1].split(',')
  for row in re.findall(r'(?mi)^\s*use mod_primary_phase_energy50_v2,only:(.*)$',s):assert set(row.split(','))<=set(public)
  target=name.replace('original_temperature47','original_temperature50v2');(emission/target).write_bytes(s.encode());generated[target]=H(s.encode());changes[name]=dict(original_sha256=H(b),new_sha256=H(s.encode()),original_HTTP_id=pin['original_HTTP_id'],original_HTTP_zip_sha256=pin['original_HTTP_full_zip_sha256'],original_HTTP_member=pin['original_HTTP_member'],complete_inverse=True,only_explicit_runtime_namespace_native_version_and_declared_ordering_edits=True,anchored_edits=edits)
 meta=dict(status='BEFORE_NATIVE_PRIMARY_PHASE_MASS_V2_ORIGINAL_WATER_COMPILE',actual_source=scope['actual_source'],retained_original_build_source=bm['actual_source'],actual_retained_BUILD_sha256=H((previous/'BUILD.json').read_bytes()),input_inventory=after,original_inputs=before,forcing_sha256=H(forcing.read_bytes()),generated=generated,caller_changes=changes,original_water_B1_equations_unchanged=True,manufactured_control_not_measurements=True,maximum_phase_interval_day=.015625,actual_input_SWTILL=0,actual_input_SWBOTB=6,compiler_calls=0,model_calls=0,whole_SWAP_energy_qualified=False,excluded_pair_actual_selections=0)
 (output/'PREPARED50V2.json').write_text(json.dumps(meta,indent=2)+chr(10));return meta

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--previous',type=pathlib.Path,required=True);p.add_argument('--view',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();prepare(a.previous,json.loads(a.view.read_bytes()),a.output)
