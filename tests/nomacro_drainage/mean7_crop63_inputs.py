"""Labelled crop/root/heat mean7 fixtures; no field calibration or model run."""
from contextlib import ExitStack
from pathlib import Path
import argparse,hashlib,json,re,subprocess,sys
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'tests/nomacro_drainage'))
from optional_selector33_archives import Archive
from frost_boundary_git_archive import GitArchiveSource
DATA='27b8ed1ed6385e5e2f80876860f936a4cd1c08c2'
STEM='SWKMEAN62_ORIGINAL_LABELLED_THERMAL_INPUTS_SOURCE_REFUSALS_AND_SOURCE_INTERFACES_RAW_V1'
PARENT='b55c81c0e1f9a23c02f519f166abfbf492c02b8f'
ADMISSION='44a2e914324fe3fdf5cc211ba38664fcde7accda'
CONTROL='mean7-crop-reference.json';H=lambda b:hashlib.sha256(b).hexdigest()
BASES=[('simple-ordinary-analytical-dry','simple','ordinary','analytical',-1500.0),('simple-log81-numerical-wet','simple','log81','numerical',None),('wofost-ordinary-numerical-wet','wofost','ordinary','numerical',None),('wofost-log81-numerical-dry','wofost','log81','numerical',-1500.0)]
CROPS={'simple':('reference/swap-4.3.1/projects/1.hupselbrook/maize.crp','maize.crp',1,'SWGERM',2,'original-simple-crop-v1','2fe2fd36d0d6901775278ee7288d04d95db09b3c1fc3b20b7ee00b7dcbc8aa33'),'wofost':('reference/swap-4.3.1/projects/2.grassgrowth/grass.crp','grass.crp',2,'SWTSUM',1,'corrected-root-mass-concentration-kg-m3-mean7-v1','d7caaba0c75ff39c3637469840210b22eeec13045974e6c7199c2d63a566a616')}
def scalar(text,key,value):
 pattern=r'(?m)^([ \t]*'+key+r'[ \t]*=[ \t]*)[^!\r\n]+'
 text,count=re.subn(pattern,lambda m:m[1]+str(value)+' ',text);assert count==1,(key,count);return text
def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R).decode().strip();assert not subprocess.check_output(['git','status','--porcelain=v1','--untracked-files=all','--ignored'],cwd=R)
 assert not a.output.exists();a.output.mkdir()
 report=dict(status='RUNNING_LABELLED_CROP63_INPUT_FACTORY',actual_factory_source=head,actual_parent_canonical=PARENT,actual_parent_admission=ADMISSION,original_thermal_input_data=DATA,historical_field_calibration=False,role='SYNTHETIC_SOFTWARE_FIXTURES_WITH_EXPLICIT_PHYSICAL_REFERENCE_NOT_ORIGINAL_FIELD_CASES',primary_window=dict(start='2002-04-30',days=4,cold_from_day=2,cold_to_day=4,upcoming_crop_end='2002-05-03'),cases=[],compiler_executions=0,model_executions=0,excluded_tillage9_model_or_negative_selections=0,canonical_admission=False)
 with ExitStack() as stack:
  archive=Archive(GitArchiveSource(R,DATA),STEM,stack);raw=archive.get('actual-inputs/INPUTS.json');prior=json.loads(raw);by_name={v['name']:v for v in prior['cases']};report['actual_parent_input_manifest_sha256']=H(raw)
  for base,crop,axis,heat,gwli in BASES:
   kinds=['water','reactive-cde','age']+(['conservative-cde'] if base in ('simple-log81-numerical-wet','wofost-log81-numerical-dry') else [])
   source_path,filename,croptype,selector,original_value,reference,original_sha=CROPS[crop]
   original=subprocess.check_output(['git','cat-file','blob',head+':'+source_path],cwd=R);assert H(original)==original_sha
   for kind in kinds:
    parent_name=kind+'-'+axis+'-'+heat;old=by_name[parent_name];name=kind+'-'+base;target=a.output/name;target.mkdir()
    for path,pin in old['input_inventory'].items():
     assert Path(path).name==path;body=archive.get('actual-inputs/'+parent_name+'/'+path);assert H(body)==pin;(target/path).write_bytes(body)
    swp=(target/'swap.swp').read_bytes().decode('cp1252')
    for key,value in [('SWCROP',1),('TSTART','2002-04-30'),('TEND','2002-05-06')]:swp=scalar(swp,key,value)
    if gwli is not None:assert -10000<=gwli<=100;swp=scalar(swp,'GWLI',gwli)
    rotation=r"(?m)^[ \t]*\d{4}-\d{2}-\d{2}[ \t]+\d{4}-\d{2}-\d{2}[ \t]+'[^'\r\n]+'[ \t]+[12][ \t]*(?:!.*)?\r?$"
    rows=list(re.finditer(rotation,swp));assert len(rows)==3
    new=" 2002-05-01 2002-05-03 '"+Path(filename).stem+"' "+str(croptype)
    swp=re.sub(rotation,lambda m:new if m.start()==rows[0].start() else '',swp)
    (target/'swap.swp').write_bytes(swp.encode('cp1252'))
    body=original.decode('cp1252');pattern=r'(?m)^([ \t]*'+selector+r'[ \t]*=[ \t]*)'+str(original_value)+r'(?=[ \t]*(?:!|$))'
    body,count=re.subn(pattern,lambda m:m[1]+'0',body);assert count==1
    (target/filename).write_bytes(body.encode('cp1252'))
    control=dict(schema='swap5-mean7-crop-reference-63-v1',reference_policy=reference,crop_file=filename,crop_type=croptype,original_crop_sha256=original_sha,timing_override=dict(selector=selector,original=original_value,value=0),role='LABELLED_SYNTHETIC_SOFTWARE_FIXTURE_NOT_FIELD_CALIBRATION')
    (target/CONTROL).write_bytes(json.dumps(control,indent=2).encode()+b'\n')
    inventory={v.name:H(v.read_bytes()) for v in sorted(target.iterdir()) if v.is_file()}
    assert set(inventory)==set(old['input_inventory'])|{CONTROL}
    assert all(inventory[n]==pin for n,pin in old['input_inventory'].items() if n not in ('swap.swp',filename))
    report['cases'].append(dict(name=name,kind=kind,crop=crop,crop_type=croptype,axis=axis,temperature_route=heat,parent_name=parent_name,parent_input_inventory=old['input_inventory'],input_inventory=inventory,explicit_physical_reference=reference,actual_original_crop_source=source_path,actual_original_crop_sha256=original_sha,explicit_labelled_changes=dict(SWCROP=1,TSTART='2002-04-30',TEND='2002-05-06',rotation=new.strip(),crop_timing=control['timing_override'],initial_GWLI=gwli if gwli is not None else 'UNCHANGED_PARENT'),activity_and_stress_measured_not_presumed=True))
 assert len(report['cases'])==14
 report['status']='FOURTEEN_LABELLED_CROP_ROOT_HEAT_MEAN7_INPUTS_WRITTEN_ZERO_COMPILER_ZERO_MODEL_NOT_QUALIFIED'
 (a.output/'INPUTS.json').write_bytes(json.dumps(report,indent=2).encode()+b'\n');print(report['status'],H((a.output/'INPUTS.json').read_bytes()),flush=True)
if __name__=='__main__':main()
