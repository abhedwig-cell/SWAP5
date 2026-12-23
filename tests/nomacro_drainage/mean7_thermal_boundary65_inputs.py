"""Source-first thermal/boundary fixtures from exact admitted64 input bytes."""
from contextlib import ExitStack
from pathlib import Path
import argparse,hashlib,json,re,subprocess,sys
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'tests/nomacro_drainage'),str(R/'app/hybrid_water')]
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
from mean7_table60_inputs import control
H=lambda b:hashlib.sha256(b).hexdigest()
DATA='50b7c8d40ca630f3459c745df9fdaaa047964c68'
PARENT='a34f630e19a2d3b076417846e8cddfebac1ef9fe'
STEM='SWKMEAN64_SIX_ACTUAL_BOUNDARY_INTERFACES_CORRECTED_INPUTS_NATIVE_POINT_LAWS_AND_ORIGINAL_FAILURE_ROLES_RAW_V3'


def main():
 p=argparse.ArgumentParser()
 for key in ('output','baseline-root'):p.add_argument('--'+key,type=Path,required=True)
 a=p.parse_args();assert not a.output.exists() and a.baseline_root.is_dir() and not list(a.baseline_root.iterdir());a.output.mkdir()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
 assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 q=dict(status='RUNNING_SOURCE_ONLY_THERMAL_BOUNDARY65_INPUT_FACTORY',actual_factory_source=head,actual_parent_canonical=PARENT,actual_parent_admission=DATA,cases=[],model_executions=0,compiler_executions=0,historical_field_calibration=False,mean2_baselines_source_only_not_runtime=True,excluded_SWTILL1_SWBOTB9_model_or_negative_selections=0,original_reader_forbidden_mean7_implicit_pair_selected=0)
 with ExitStack() as stack:
  old=Archive(GitArchiveSource(R,DATA),STEM,stack);assert old.record['sha256']=='0b8bff28d031c23ab8e45b474663d9f4906e9b8831d35092fc26acc37fbdc6e3'
  parent=old.get('actual-corrected-inputs-v2/INPUTS.json');assert H(parent)=='41d895cd01e6675d966bf3b2a49c0607de687168086048d04b156a5d309ce41d'
  q['parent_manifest_sha256']=H(parent)
  for item in json.loads(parent)['cases']:
   source={n:old.get('actual-corrected-inputs-v2/'+item['name']+'/'+n) for n in item['input_inventory']}
   assert {n:H(b) for n,b in source.items()}==item['input_inventory']
   for route,selector in [('analytical',1),('numerical',2)]:
    name=item['name']+'-'+route;target=a.output/name;baseline=a.baseline_root/name;target.mkdir();baseline.mkdir();text=source['swap.swp'].decode('cp1252')
    changes=dict(SWHEA=1,SWCALT=selector)
    if item['kind']=='reactive-cde':changes['GAMPAR']=0.05
    for key,value in changes.items():text=control(text,key,str(value))
    files=dict(source);files['swap.swp']=text.encode('cp1252');mean2=dict(files);mean2['swap.swp']=control(text,'SWKMEAN','2').encode('cp1252')
    for root,contents in [(target,files),(baseline,mean2)]:
     for filename,body in contents.items():(root/filename).write_bytes(body)
    inventory={n:H(b) for n,b in files.items()};assert all(inventory[n]==item['input_inventory'][n] for n in inventory if n!='swap.swp')
    q['cases'].append(dict(name=name,parent_name=item['name'],kind=item['kind'],axis=item['axis'],bottom=item['bottom'],drainage=item['drainage'],temperature_route=route,input_inventory=inventory,mean2_source_only_inventory={n:H(b) for n,b in mean2.items()},parent_input_inventory=item['input_inventory'],explicit_labelled_changes=changes,existing_thermal62_GAMPAR_software_sensitivity_reused=item['kind']=='reactive-cde',original_forcing=item['forcing'],role='LABELLED_NEW_SOURCE_ONLY_THERMAL_BOUNDARY_COMPOSITION_NOT_FIELD_CALIBRATION'))
 assert len(q['cases'])==80
 q['status']='EIGHTY_LABELLED_THERMAL_BOUNDARY65_INPUTS_AND_UNEXECUTED_MEAN2_BASELINES_WRITTEN'
 out=a.output/'INPUTS.json';out.write_bytes(json.dumps(q,indent=2).encode()+b'\n');print(q['status'],H(out.read_bytes()))


if __name__=='__main__':main()
