"""Explicit independent-reader changes for the internal port and new raw format."""
import hashlib,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[2];H=lambda b:hashlib.sha256(b).hexdigest()
def derive():
 records=[]
 def emit(name,transform):
  old=(ROOT/'tests/nomacro_energy48'/name).read_bytes();s=old.decode().replace('\r\n','\n');patches=[]
  def patch(a,b):
   nonlocal s
   assert s.count(a)==1,(name,a,s.count(a));s=s.replace(a,b);patches.append(dict(before=a,after=b))
  s=transform(s,patch)
  # Apply recorded anchors to the returned text as well: transform's immutable
  # string argument cannot observe writes to the enclosing variable.
  for row in patches:
   assert s.count(row['before'])==1,(name,row['before']);s=s.replace(row['before'],row['after'])
  target=ROOT/'tests/nomacro_energy49'/name
  if target.exists():
   prior=json.loads((ROOT/'tests/nomacro_energy49/READER_DERIVATION_V1.json').read_bytes())
   assert H(target.read_bytes())==next(r['new_sha256']for r in prior['files']if r['name']==name)
  target.write_text(s,encoding='utf-8',newline='\n');records.append(dict(name=name,old_sha256=H(old),new_sha256=H(target.read_bytes()),anchored_patches=patches))
 def fixture(s,patch):
  # Update source checker only; binary packing independently retains Fortran order.
  patch('from tests.nomacro_energy48.source import check','from tests.nomacro_energy49.source import check')
  patch('from tests.nomacro_energy48.generate_phase_codec import TYPES','from tests.nomacro_energy49.generate_codecs import schema49\nTYPES=schema49()')
  patch("execution['actual_reported_cases']==9","execution['actual_reported_cases']==10")
  patch("inter=next(lines).split();joint=next(lines).split()","inter=next(lines).split();transfer=next(lines).split();assert transfer[0]=='TRANSFER49';joint=next(lines).split()")
  patch("external_receiver_validated=inter[3]=='T'","internal_receiver_validated=inter[3]=='T'")
  patch("phase_source_closure_j_m2=inter[8],soil=s","phase_source_closure_j_m2=inter[8],internal_mass_residual_kg_m2=transfer[3],internal_enthalpy_residual_j_m2=transfer[4],soil_liquid_receive_energy_j_m2=float(transfer[1]),combined_exterior_energy_j_m2=float(transfer[2]),soil=s")
  return s.replace('CASE48-','CASE49-').replace('CACHE48-','CACHE49-').replace('ORIGINAL48-','ORIGINAL49-').replace('S5PC4801','S5PC4901').replace('external_soil_energy_j_m2','soil_boundary_energy_j_m2').replace('external_phase_energy_j_m2','phase_boundary_energy_j_m2')
 emit('cache_fixture.py',fixture)
 emit('run_cache.py',lambda s,p:s.replace('nomacro_energy48.source','nomacro_energy49.source').replace('owner48.exe','owner49.exe').replace("else'owner48'","else'owner49'").replace('CACHE48-','CACHE49-').replace('ORIGINAL48-','ORIGINAL49-'))
 def reader(s,patch):
  patch('from tests.nomacro_energy48.source import check,git','from tests.nomacro_energy49.source import check,git')
  patch("prior['negative_cases']==7","prior['negative_cases']==8")
  patch("actual['contact_available'][0]=True;qa,parts=atmosphere(a,ts)","actual['contact_available'][0]=True;actual['water_boundary_t'][0]=float(ts);actual['water_boundary_available'][0]=True;qa,parts=atmosphere(a,ts)")
  patch("outer=exterior(q,soil['temperature'])+(qa-vapor-drain)/10000","received=EX(q['water_cp'])*EX(q['water_face'][0])*ts;outer=exterior(actual,soil['temperature'])-received+(qa-vapor)/10000")
  patch("wx=-EX(phase['liquid_export'])-EX(phase['vapor_export'])","wx=10*(-EX(q['water_face'][-1])+sum((EX(i)-EX(o)for i,o in zip(q['water_in'],q['water_out'])),D(0)))-EX(phase['vapor_export'])")
  patch("['ACTUAL_REFUSAL','4824','4704','4504','2','F']","['ACTUAL_REFUSAL','4924','4704','4504','2','F']")
  return s.replace('S5PB4801','S5PB4901').replace('CASE48-','CASE49-').replace('CACHE48-','CACHE49-').replace('OWNED48_LOCAL_COMPOSITION_PASS','OWNED49_LOCAL_COMPOSITION_PASS').replace('mod_terminal_phase_surface48.f90','mod_terminal_liquid_soil49.f90')
 emit('read_owned.py',reader)
 (ROOT/'tests/nomacro_energy49/READER_DERIVATION_V1.json').write_text(json.dumps(dict(schema='ENERGY49_EXPLICIT_INDEPENDENT_READER_DERIVATION_V1',files=records,model_calls=0,qualified=False),indent=2,sort_keys=True)+'\n')
if __name__=='__main__':derive()
