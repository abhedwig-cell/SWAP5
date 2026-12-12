"""Two explicit source-only Snow parent controls; no active climate or model claim."""
from pathlib import Path
from contextlib import ExitStack
import argparse,hashlib,json,re,subprocess,sys
R=Path(__file__).resolve().parents[2];sys.path[:0]=[str(R/'tests/nomacro_drainage')]
from frost_boundary_git_archive import GitArchiveSource
from optional_selector33_archives import Archive
H=lambda b:hashlib.sha256(b).hexdigest()
PARENT='eb778d199e00657812c506381ec7f8a569863f6f'
STEM='SWKMEAN65_ORIGINAL_THERMAL_BOUNDARY_INPUT_DELTAS_SOURCE_PARENTS_AND_ACTUAL_PUBLIC_REFUSALS_RAW_V1'
def main():
 p=argparse.ArgumentParser();p.add_argument('--parent-inputs',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();g=lambda *v:subprocess.check_output(['git',*v],cwd=R)
 head=g('rev-parse','HEAD').decode().strip();assert not g('status','--porcelain=v1','--untracked-files=all','--ignored') and not a.output.exists()
 parent_raw=(a.parent_inputs/'INPUTS.json').read_bytes();parent=json.loads(parent_raw)
 with ExitStack() as st:
  old=Archive(GitArchiveSource(R,PARENT),STEM,st);names=[n for n,pin in old.record['members'].items() if n.endswith('/INPUTS.json') and pin['sha256']==H(parent_raw)];assert len(names)==1 and old.get(names[0])==parent_raw;old_manifest_member=names[0]
 a.output.mkdir();cases=[]
 for name in ('water-ordinary-groundwater1-numerical','conservative-cde-ordinary-groundwater1-numerical'):
  item=next(v for v in parent['cases'] if v['name']==name);original={n:(a.parent_inputs/name/n).read_bytes() for n in item['input_inventory']};assert all(H(b)==item['input_inventory'][n] for n,b in original.items())
  stem=name+'-snow-source';inventories={}
  for mean in (7,2):
   root=a.output/('mean'+str(mean))/stem;root.mkdir(parents=True);files=dict(original);text=files['swap.swp'].decode('cp1252')
   before=text;text,count=re.subn(r'(?mi)^([ \t]*SWSNOW[ \t]*=[ \t]*)0(?=[ \t]*(?:!|$))',lambda m:m[1]+'1',text);assert count==1
   if mean==2:text,count=re.subn(r'(?mi)^([ \t]*SWKMEAN[ \t]*=[ \t]*)7(?=[ \t]*(?:!|$))',lambda m:m[1]+'2',text);assert count==1
   files['swap.swp']=text.encode('cp1252')
   for n,b in files.items():(root/n).write_bytes(b)
   inventories[mean]={n:H(b) for n,b in files.items()}
  cases.append(dict(name=stem,parent_case=name,kind=item['kind'],axis='ordinary',bottom=1,drainage=1,crop='disabled',crop_type=0,temperature_route='numerical',input_inventory=inventories[7],mean2_source_only_inventory=inventories[2],original_parent_input_inventory=item['input_inventory'],explicit_new_changes=dict(SWSNOW=[0,1]),mean2_control_only_delta=dict(SWKMEAN=[7,2]),new_weather_or_active_snow_period_selected=False))
 q=dict(status='LABELLED67_TWO_SNOW_MEAN7_AND_MEAN2_SOURCE_INTERFACE_CONTROLS_NOT_RUNTIME_QUALIFIED',actual_factory_source=head,actual_parent_canonical=PARENT,actual_parent_manifest_sha256=H(parent_raw),actual_parent_archive=STEM,actual_parent_manifest_member=old_manifest_member,cases=cases,model_executions=0,compiler_executions=0,historical_field_calibration=False,role='Original unchanged inputs and existing output/state owners; only explicit Snow and mean2 source-control selector deltas',active_Frost_selected=False,excluded_SWTILL1_SWBOTB9_model_or_negative_selections=0,canonical_admission=False)
 (a.output/'INPUTS.json').write_bytes(json.dumps(q,indent=2).encode()+b'\n');print(q['status'],len(cases),H((a.output/'INPUTS.json').read_bytes()),flush=True)
if __name__=='__main__':main()
