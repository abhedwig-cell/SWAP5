"""Independent whole-source comparisons to the actual emitted mean2 parents."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'app/hybrid_water'))
H=lambda b:hashlib.sha256(b).hexdigest()

def main():
 p=argparse.ArgumentParser()
 for name in ('inputs','parent','postimage','report'):p.add_argument('--'+name,required=True,type=Path)
 a=p.parse_args();manifest=json.loads((a.inputs/'INPUTS.json').read_bytes())
 from experimental_project import load
 import mean7_table60_native as water
 import mean7_constituents61_native as constituent
 from mean7_irrigation70 import cde_parent
 from mean7_constituents61_age_state import parent as age_parent
 from mean7_constituents61_age_numeric import parent as provider_parent
 rows=[]
 for i,item in enumerate(manifest['cases']):
  project=load(a.inputs/item['name'],original_output=True,soil_table_policy='original-tspack-v1',water_polish_policy='strict-water-always-polish-v1')
  before=a.parent/('c'+str(i))/'bundle';after=a.postimage/('c'+str(i))/'bundle'
  old={p.name:p.read_text(encoding='cp1252') for p in before.glob('*.f90')}
  new={p.name:p.read_text(encoding='cp1252') for p in after.glob('*.f90')}
  assert set(new)==set(old)|{'MOD_Kavg_Szym.f90'},(item['name'],set(new)^set(old))
  changed={n for n in old if old[n]!=new[n]}
  expected={'macropore.f90'}
  if project.solute:expected.add('solute.f90')
  if project.age:expected.update(('solute.f90','mod_b111_age_tracer_substep.f90'))
  assert changed==expected,(item['name'],changed,expected)
  for name in changed:
   text=new[name]
   if name=='macropore.f90':text=constituent.inverse_macro(text,project) if project.solute or project.age else water.inverse_macro(text,project)
   elif name=='solute.f90':text=age_parent(text) if project.age else cde_parent(text)
   else:text=provider_parent(text)
   assert text==old[name],(item['name'],name)
  rows.append(dict(name=item['name'],kind=item['kind'],complete_parent_source_hashes={n:H(b.encode('cp1252')) for n,b in old.items()},complete_postimage_source_hashes={n:H(b.encode('cp1252')) for n,b in new.items()},whole_original_sources_equal_after_exact_declared_inverse=True,unchanged_files=sorted(set(old)-changed),declared_inverted_files=sorted(changed),new_immutable_input_module='MOD_Kavg_Szym.f90'))
 q=dict(status='ALL_EIGHTEEN_ACTUAL_FIXED_IRRIGATION70_WHOLE_SOURCE_PARENTS_AND_EXACT_NATIVE_CONSTITUENT_INVERSES_PASS',actual_reader_source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip(),contexts=rows,compiler_executions=0,model_executions=0,numerical_runtime_equivalence_claimed=False)
 a.report.write_text(json.dumps(q,indent=2)+'\n',encoding='utf8');print(q['status'])

if __name__=='__main__':main()
