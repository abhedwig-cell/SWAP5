"""Labelled boundary64 inputs from exact accepted constituent61 archive members."""
from contextlib import ExitStack
from pathlib import Path
import argparse,hashlib,json,re,subprocess,sys
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
from mean7_table60_inputs import control
D='645f86b1779ade6f4b159bbfe47dd9a868f7ccd2';M='c7e5719066ca7464698085d5a21199be94c4bd61'
STEM='SWKMEAN61_REAL_SORPTION_A_CORRECTED_CDE_NATIVE_PUBLIC_AND_ORIGINAL_AGE_INPUT_FAILURE_RAW_V5'
PREFIX='actual-inputs-v2/'
H=lambda b:hashlib.sha256(b).hexdigest()
CASES=[('groundwater1',1,1),('flux2',2,1),('pressure5',5,1),('plate8',8,1),('undrained6',6,0)]

def table(text,header,rows):
 pattern=r'(?ims)^([ \t]*'+header+r'[^\r\n]*\r?\n)(.*?)(?=^[ \t]*\* End of table)'
 assert len(re.findall(pattern,text))==1,header
 return re.sub(pattern,lambda m:m[1]+rows,text,count=1)

def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--baseline-root',type=Path,required=True);a=p.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 assert not a.output.exists() and a.baseline_root.is_dir() and not list(a.baseline_root.iterdir());a.output.mkdir()
 q=dict(status='RUNNING_LABELLED_BOUNDARY64_INPUT_FACTORY',actual_factory_source=head,actual_parent_canonical=M,actual_parent_admission=D,actual_original_accepted_input_archive=STEM,parent_archive_data=D,historical_field_calibration=False,actual_original_mean7_tables_weather_soil_and_crop_inputs_unchanged=True,source_only_mean2_baselines_are_not_runtime_evidence=True,cases=[],compiler_executions=0,model_executions=0,excluded_SWTILL1_SWBOTB9_model_or_negative_selections=0,canonical_admission=False)
 with ExitStack() as stack:
  old=Archive(GitArchiveSource(R,D),STEM,stack);assert old.record['sha256']=='9567f973053660dbdfa40df2fd7fbd2b60c09ad7413edf63d097210337575fd9'
  manifest=old.get(PREFIX+'INPUTS.json');assert H(manifest)=='88110ba1f09f02c68fe056b1091e9e983baf1c7e0f6bf404ac40a28270bd9e6a';q['actual_parent_input_manifest_sha256']=H(manifest);parents={r['name']:r for r in json.loads(manifest)['cases']}
  q['accepted_parent_role']='Every corrected v2 member independently matched to actual positive Ubuntu61 input artifact; old mixed-archive initial v1 AGE decks lacked AGEMLTB and remain original failed-input evidence.'
  for axis in ['ordinary','log81']:
   for kind in ['water','conservative-cde','reactive-cde','age']:
    parent_name=('conservative-cde' if kind=='water' else kind)+'-'+axis;parent=parents[parent_name]
    source={n:old.get(PREFIX+parent_name+'/'+n) for n in parent['input_inventory']};assert all(H(b)==parent['input_inventory'][n] for n,b in source.items())
    for label,bottom,drainage in CASES:
     name=kind+'-'+axis+'-'+label;target=a.output/name;baseline=a.baseline_root/name;target.mkdir();baseline.mkdir();text=source['swap.swp'].decode('cp1252')
     changes=dict(SWBOTB=bottom,SWDRA=drainage)
     if kind=='water':changes['SWSOLU']=0
     for key,value in changes.items():text=control(text,key,str(value))
     forcing=None
     if bottom in (1,2,5):
      if bottom==1:header='DATE1';values=(-95.,-110.);bounds=(-10000.,1000.);units='cm groundwater level, original datum'
      elif bottom==2:header='DATE2';values=(-.02,.015);bounds=(-100.,100.);units='cm/day, original positive upward convention';text=control(text,'SW2','2');changes['SW2']=2
      else:header='DATE5';values=(-95.,-110.);bounds=(-1e10,1000.);units='cm pressure head at lowest compartment'
      assert all(bounds[0]<=v<=bounds[1] for v in values)
      rows=[('2002-03-29',values[0]),('2002-03-31',values[0]),('2002-04-01',values[1]),('2002-04-04',values[1])]
      text=table(text,header,''.join(' '+day+' '+str(value)+'\n' for day,value in rows));forcing=dict(table=header,rows=rows,units=units,original_reader_bounds=bounds,future_knot_selected_for_cold2to4='2002-04-01',software_fixture_not_measured_field_data=True)
     elif bottom==8:
      pattern=r'(?mi)^([ \t]*HPLATE[ \t]*=)[^!\r\n]+'
      if re.search(pattern,text):text,n=re.subn(pattern,lambda m:m[1]+' -20.0 ',text);assert n==1
      else:text+='\n* Explicit labelled software suction plate, original optional parameter\nHPLATE = -20.0\n'
      changes['HPLATE']=-20.;forcing=dict(pressure_cm=-20.,original_reader_bounds=[-1000.,0.],software_fixture_not_measured_field_data=True)
     actual=dict(source);actual['swap.swp']=text.encode('cp1252');mean2=dict(actual);mean2['swap.swp']=control(text,'SWKMEAN','2').encode('cp1252')
     for root,files in [(target,actual),(baseline,mean2)]:
      for n,b in files.items():
       dest=root/n;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
     inventory={n:H(b) for n,b in actual.items()};baseline_inventory={n:H(b) for n,b in mean2.items()};assert all(inventory[n]==parent['input_inventory'][n] for n in inventory if n!='swap.swp')
     assert all(inventory[n]==baseline_inventory[n] for n in inventory if n!='swap.swp')
     q['cases'].append(dict(name=name,kind=kind,axis=axis,bottom=bottom,drainage=drainage,parent_name=parent_name,parent_input_inventory=parent['input_inventory'],input_inventory=inventory,mean2_source_only_baseline_inventory=baseline_inventory,explicit_labelled_changes=changes,forcing=forcing,immutable_original_table_sha256=parent['parent_table_sha256'],old_qualified_period_reexecution_selected=False))
 assert len(q['cases'])==40;q['status']='FORTY_LABELLED_ORIGINAL_MEAN7_BOUNDARY_INPUTS_AND_EXPLICIT_UNEXECUTED_MEAN2_BASELINES_WRITTEN'
 out=a.output/'INPUTS.json';out.write_bytes(json.dumps(q,indent=2).encode()+b'\n');print(q['status'],H(out.read_bytes()),flush=True)
if __name__=='__main__':main()
