"""Independent whole-source comparisons to the actual emitted mean2 parents."""
from pathlib import Path
import argparse,hashlib,io,json,subprocess,sys,zipfile
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'))
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for name in ('inputs','postimage','report'):p.add_argument('--'+name,required=True,type=Path)
 p.add_argument('--parent',type=Path);p.add_argument('--parent-data');p.add_argument('--water-polish-policy',default='strict-water-always-polish-v1')
 a=p.parse_args();manifest=json.loads((a.inputs/'INPUTS.json').read_bytes())
 from experimental_project import load
 import mean7_table60_native as water
 import mean7_constituents61_native as constituent
 from mean7_irrigation70 import cde_parent
 from mean7_constituents61_age_state import parent as age_parent
 from mean7_constituents61_age_numeric import parent as provider_parent
 from mean7_irrigation70_water_polish import POLICY as POLISH_POLICY,parent as head_parent
 from mean7_irrigation70_native_guard import parent as irrigation_parent
 assert bool(a.parent)!=bool(a.parent_data)
 retained=None
 if a.parent_data:
  assert a.parent_data=='dd218f3b39545caf297b2b377b90b77621d294e9'
  stem='SWKMEAN70_ORIGINAL_SOURCE_INPUTS_MEAN2_PARENTS_MEAN7_POSTIMAGES_AND_ACTUAL_REFUSAL_ROLES_RAW_V1'
  blob=lambda name:subprocess.check_output(['git','cat-file','blob',a.parent_data+':integration/f-ci/nomacro-complete01/'+name],cwd=R)
  pin=json.loads(blob(stem+'.json'));body=blob(stem+'.zip');assert len(body)==pin['bytes'] and H(body)==pin['sha256']
  retained=zipfile.ZipFile(io.BytesIO(body));assert retained.testzip() is None
  for name,member in pin['members'].items():b=retained.read(name);assert len(b)==member['bytes'] and H(b)==member['sha256']
 rows=[]
 for i,item in enumerate(manifest['cases']):
  project=load(a.inputs/item['name'],original_output=True,soil_table_policy='original-tspack-v1',water_polish_policy=a.water_polish_policy)
  after=a.postimage/('c'+str(i))/'bundle'
  if retained:
   prefix='actual-mean2-parent-v2/c'+str(i)+'/bundle/'
   old={name[len(prefix):]:retained.read(name).decode('cp1252').replace('\r\n','\n') for name in retained.namelist() if name.startswith(prefix) and name.endswith('.f90')}
  else:
   before=a.parent/('c'+str(i))/'bundle';old={p.name:p.read_text(encoding='cp1252') for p in before.glob('*.f90')}
  new={p.name:p.read_text(encoding='cp1252') for p in after.glob('*.f90')}
  assert set(new)==set(old)|{'MOD_Kavg_Szym.f90'},(item['name'],set(new)^set(old))
  changed={n for n in old if old[n]!=new[n]}
  expected={'macropore.f90'}
  expected.add('irrigation.f90')
  if a.water_polish_policy==POLISH_POLICY:expected.add('headcalc.f90')
  if project.solute:expected.add('solute.f90')
  if project.age:expected.update(('solute.f90','mod_b111_age_tracer_substep.f90'))
  assert changed==expected,(item['name'],changed,expected)
  for name in changed:
   text=new[name]
   if name=='macropore.f90':text=constituent.inverse_macro(text,project) if project.solute or project.age else water.inverse_macro(text,project)
   elif name=='irrigation.f90':text=irrigation_parent(text,project)
   elif name=='headcalc.f90':text=head_parent(text)
   elif name=='solute.f90':text=age_parent(text) if project.age else cde_parent(text)
   else:text=provider_parent(text)
   assert text==old[name],(item['name'],name)
  rows.append(dict(name=item['name'],kind=item['kind'],complete_parent_source_hashes={n:H(b.encode('cp1252')) for n,b in old.items()},complete_postimage_source_hashes={n:H(b.encode('cp1252')) for n,b in new.items()},whole_original_sources_equal_after_exact_declared_inverse=True,unchanged_files=sorted(set(old)-changed),declared_inverted_files=sorted(changed),new_immutable_input_module='MOD_Kavg_Szym.f90'))
 q=dict(status='ALL_EIGHTEEN_ACTUAL_FIXED_IRRIGATION70_WHOLE_SOURCE_PARENTS_AND_EXACT_NATIVE_CONSTITUENT_INVERSES_PASS',actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),contexts=rows,compiler_executions=0,model_executions=0,numerical_runtime_equivalence_claimed=False)
 a.report.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(q['status'])

if __name__=='__main__':main()
