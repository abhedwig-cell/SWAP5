"""Source-only labelled crop/boundary fixtures; exact parent inputs, no model calls."""
from pathlib import Path
import argparse,copy,hashlib,json,re,subprocess,sys
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from mean7_table60_inputs import control
H=lambda b:hashlib.sha256(b).hexdigest()
P='integration/f-ci/nomacro-complete01/'
PARENT='7a993d8b47bf85c3d9f865a53fed079d68c660ea'
ADMISSION='9712d2e5f5e33dad2ecb86084c79c41266a81de3'
THERMAL=('SWKMEAN65_ORIGINAL_THERMAL_BOUNDARY_INPUT_DELTAS_SOURCE_PARENTS_AND_ACTUAL_PUBLIC_REFUSALS_RAW_V1','original-new-thermal-input-delta/INPUTS.json','b7256df1fec47e815656256fb76d5b9485ded3a25710c3fbac1b7628554b6792')
CROP=('SWKMEAN63_ORIGINAL_STRESS_INACTIVE_COUNTEREXAMPLE_AND_LABELLED_DRY_INPUT_DELTA_RAW_V3','revised-inputs/INPUTS.json','5e464d13a56359519223ed9fccb78bae0fe5832d6c884b09b7840aa76674a29b')
DATES={'2002-03-29':'2002-04-30','2002-03-31':'2002-05-02','2002-04-01':'2002-05-03','2002-04-04':'2002-05-06'}
ROTATION=r"(?m)^[ \t]*\d{4}-\d{2}-\d{2}[ \t]+\d{4}-\d{2}-\d{2}[ \t]+'[^'\r\n]+'[ \t]+[12][ \t]*(?:!.*)?\r?$"

def git(*args):return subprocess.check_output(['git',*args],cwd=R)

def parent(root,identity):
 raw=(root/'INPUTS.json').read_bytes();assert H(raw)==identity[2]
 meta=json.loads(git('cat-file','blob',ADMISSION+':'+P+identity[0]+'.json'))
 assert meta['members'][identity[1]]==dict(bytes=len(raw),sha256=H(raw))
 doc=json.loads(raw)
 for case in doc['cases']:
  assert all(Path(n).name==n for n in case['input_inventory'])
  for n,pin in case['input_inventory'].items():assert H((root/case['name']/n).read_bytes())==pin
 return doc

def main():
 p=argparse.ArgumentParser()
 for n in ('parent-thermal-inputs','parent-crop-inputs','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();head=git('rev-parse','HEAD').decode().strip()
 assert not git('status','--porcelain=v1','--untracked-files=all','--ignored')
 assert not a.output.exists()
 thermal=parent(a.parent_thermal_inputs,THERMAL);crop=parent(a.parent_crop_inputs,CROP)
 assert len(thermal['cases'])==80 and len(crop['cases'])==14
 a.output.mkdir()
 report=dict(status='RUNNING_SOURCE_ONLY_LABELLED_CROP_BOUNDARY66_INPUT_FACTORY',actual_factory_source=head,actual_parent_canonical=PARENT,actual_parent_admission=ADMISSION,parent_manifest_sha256=dict(thermal=THERMAL[2],crop=CROP[2]),parent_inputs_verified_against_versioned_manifest_pins=True,primary_window=dict(start='2002-04-30',days=4,cold_from_day=2,cold_to_day=4,crop_start='2002-05-01',crop_end='2002-05-03',future_boundary_knot='2002-05-03'),cases=[],compiler_executions=0,model_executions=0,historical_field_calibration=False,role='LABELLED_SYNTHETIC_SOFTWARE_FIXTURES_NOT_ORIGINAL_FIELD_CASES',excluded_SWTILL1_SWBOTB9_model_or_negative_selections=0,canonical_admission=False)
 for item in thermal['cases']:
  kinds=['simple']+(['wofost'] if item['temperature_route']=='numerical' else [])
  for cropkind in kinds:
   options=[v for v in crop['cases'] if v['crop']==cropkind and v['temperature_route']==item['temperature_route']]
   options.sort(key=lambda v:(v['axis']!=item['axis'],v['kind']!=item['kind'],v['kind']!='water',v['name']))
   assert options;old=options[0];oldroot=a.parent_crop_inputs/old['name'];croptext=(oldroot/'swap.swp').read_bytes().decode('cp1252')
   rotation=re.findall(ROTATION,croptext);assert len(rotation)==1
   source=a.parent_thermal_inputs/item['name'];files={n:(source/n).read_bytes() for n in item['input_inventory']}
   text=files['swap.swp'].decode('cp1252');rows=list(re.finditer(ROTATION,text));assert len(rows)==3
   text=re.sub(ROTATION,lambda m:rotation[0] if m.start()==rows[0].start() else '',text)
   gwli=re.findall(r'(?mi)^\s*GWLI\s*=\s*([^!\r\n]+)',croptext);assert len(gwli)==1
   initial=float(gwli[0]);assert initial in (-75.,-7000.)
   changes=dict(SWCROP=1,TSTART='2002-04-30',TEND='2002-05-06',GWLI=initial)
   for key,value in changes.items():text=control(text,key,str(value))
   forcing=copy.deepcopy(item['original_forcing'])
   if forcing is not None and 'rows' in forcing:
    for row in forcing['rows']:
     olddate=row[0];assert olddate in DATES
     pattern=r'(?m)^([ \t]*)'+re.escape(olddate)+r'(?=[ \t]+[-+0-9])'
     text,count=re.subn(pattern,lambda m:m[1]+DATES[olddate],text);assert count==1,(item['name'],olddate,count)
     row[0]=DATES[olddate]
    forcing['future_knot_selected_for_cold2to4']='2002-05-03'
   reference=json.loads((oldroot/'mean7-crop-reference.json').read_bytes());filename=reference['crop_file']
   assert old['crop_type']==reference['crop_type'] and reference['role']=='LABELLED_SYNTHETIC_SOFTWARE_FIXTURE_NOT_FIELD_CALIBRATION'
   files[filename]=(oldroot/filename).read_bytes();files['mean7-crop-reference.json']=(oldroot/'mean7-crop-reference.json').read_bytes();files['swap.swp']=text.encode('cp1252')
   name=item['name']+'-'+cropkind;target=a.output/name;target.mkdir()
   for n,b in files.items():(target/n).write_bytes(b)
   unchanged={n:pin for n,pin in item['input_inventory'].items() if n not in ('swap.swp',filename)}
   assert all(H(files[n])==pin for n,pin in unchanged.items())
   report['cases'].append(dict(name=name,parent_thermal_case=item['name'],parent_crop_reference_case=old['name'],kind=item['kind'],axis=item['axis'],bottom=item['bottom'],drainage=item['drainage'],temperature_route=item['temperature_route'],crop=cropkind,crop_type=old['crop_type'],explicit_physical_reference=old['explicit_physical_reference'],original_crop_sha256=reference['original_crop_sha256'],input_inventory={n:H(b) for n,b in files.items()},parent_thermal_input_inventory=item['input_inventory'],parent_crop_input_inventory=old['input_inventory'],explicit_labelled_changes=changes,rotation=rotation[0].strip(),original_boundary_values_unchanged=True,original_forcing=forcing,forcing_date_shift_days=32 if forcing is not None and 'rows' in forcing else None,activity_and_stress_measured_not_presumed=True))
 assert len(report['cases'])==120 and len({v['name'] for v in report['cases']})==120
 report['status']='ONE_HUNDRED_TWENTY_LABELLED_CROP_BOUNDARY66_SOURCE_INPUTS_WRITTEN_ZERO_MODELS_NOT_QUALIFIED'
 out=a.output/'INPUTS.json';out.write_bytes(json.dumps(report,indent=2).encode()+b'\n');print(report['status'],H(out.read_bytes()),flush=True)
if __name__=='__main__':main()
